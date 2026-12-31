# ThinkCentre · P2 · Скрытая подписка при запаздывающем обновлении каталога

**Flash · задание `p2-subscription-hidden-inventory-2026-12-31-392c53c7` · 31 декабря 2026 года.**

[Проверка двух подписок на R5](https://github.com/1521572-lang/xgw/blob/98bc64d030f0b3de2bd46995b71623a236a473ee/docs/reports/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2.md) подтвердила 166 уникальных случаев. Следующий шаг проверяет изменение настроек между двумя обновлениями каталога. В коде панели найден путь, при котором после скрытия подписки её серверы ещё попадают в выдачу из старого inventory.json или из снимка ядра. Сначала воспроизведите это на исходном R5. Затем проверьте исправление в отдельном временном префиксе с единственной заменой watch/panel.py. При совпадении отпечатков проверьте отдельный учёт источников и сохранение блокировки мобильного сервера. Выводы относятся к тестовым каталогам.

**Границы.** Только Flash. На ThinkCentre разрешены операции Git, сверка SHA и временные файлы для переноса в VM. Запуск Qt, сбор сигналов, диагностику и сверку XML выполняйте только в одноразовой Ubuntu 24.04 amd64 без сети, обычным пользователем. Для каждого архива используйте отдельное временное дерево. Рабочий шлюз, конфигурацию, подписки, БД и журналы не трогайте. Не запускайте CI, службы, наблюдение, строгий допуск, установку на шлюз, откат, выпуск или слияние. Установка R5 требует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `392c53c7b7a6f36992337d1a9aff0b190c01f23a` |
| Родитель | `64192ac2ea8c403872dfead09a3b854fb23ca4f9` |
| Ref | `refs/heads/codex/subscription-hidden-inventory-20261231` |
| SHA-256 бандла | `f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4` |
| candidate.tar | `e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b` |
| parent.tar | `a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc` |
| files | `705e0be51656bebc23051c0ed4a9659929d8ee98c6a07e5a0c953d79a72ae7e1` |
| delta5 | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| src/xgw/watch/panel.py · R5 | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` |
| src/xgw/watch/panel.py · кандидат | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` |
| Список девяти модулей · R5 | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| Список девяти модулей · кандидат | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| test_subscription_pipeline.py · родитель | `b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13` |
| test_subscription_pipeline.py · кандидат | `4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965` |
| test_vpn_ui_dashboard.py | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` |
| test_panel.py | `f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3` |
| release_subscription_prefix.py · родитель | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` |
| release_subscription_prefix.py · кандидат | `4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45` |
| release_handoff_bundle.py | `644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Отчёт о двух подписках | `98bc64d030f0b3de2bd46995b71623a236a473ee` |
| MD | `7b0daa98d300230dcd8cbcb274a4080ff53baaa77da801e7c5cf82f01f74f54f` |
| JSON | `92591b4312ea96b3a9d8e3515f8c3ffde3df37e8429c834dfe4ae8fc2d3274ee` |
| Предыдущий отчёт об архиве | `19b25cec7c9006b84f008d159ea03bbef4178eeb` |
| MD · архив | `6bb4e84e58b5cb0a0083f47774a571f2670911d79e815937b04917e141384922` |
| JSON · архив | `0d33bb0a4c849abd29a40683731912c6f63209a6698cbe7eaa87a8b36eeb4eaf` |
| DASHBOARD.xml | `e7ca80d52e90e4ece06cfe22bd69d1b6ea83597caf91af9968e7a1b7d559a310` |
| X11.xml | `508a87d2b91dbdc37321b0df3d3cfedc91af55b63ba510d1e6a169755cba3ec9` |
| PANEL_STATE.xml | `0e715672675aef5507abbdf464581995f54241cd1b60d170972bb38e5b098e3a` |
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
code=392c53c7b7a6f36992337d1a9aff0b190c01f23a
parent=64192ac2ea8c403872dfead09a3b854fb23ca4f9
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-hidden-inventory-20261231
card=docs/handoff/P2-SUBSCRIPTION-HIDDEN-INVENTORY-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p2-subscription-hidden-inventory.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-hidden-inventory.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "580d2c91702bb183476f72d3f76bd6e6aa898004" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p2-subscription-hidden-inventory-2026-12-31-392c53c7' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p2-subscription-hidden-inventory-2026-12-31-392c53c7.{md,json})"
test "$(git rev-parse "$task^")" = 98bc64d030f0b3de2bd46995b71623a236a473ee
test "$(git rev-parse "$task^^")" = 7488f79c57d1b9521dd753794314e9d2ab6cf112
test "$(git rev-parse "$task^^^")" = 13a4f73ceefaf56bc38ab9151f434ba0bd58cbb0
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx 'f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-r5-mobile-mix-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r5-mobile-mix-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "13a4f73ceefaf56bc38ab9151f434ba0bd58cbb0:docs/handoff/P2-SUBSCRIPTION-R5-MOBILE-MIX-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '2f51574ced92505807a5e60221ab9304a3e9c7e8c3929b144bfd98a7b1414ccf  -'
git show "13a4f73ceefaf56bc38ab9151f434ba0bd58cbb0:docs/handoff/artifacts/xgw-p2-subscription-r5-mobile-mix.bundle" | sha256sum | grep -Fx '88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4  -'
git show "98bc64d030f0b3de2bd46995b71623a236a473ee:docs/reports/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2.md" | sha256sum | grep -Fx '7b0daa98d300230dcd8cbcb274a4080ff53baaa77da801e7c5cf82f01f74f54f  -'
git show "98bc64d030f0b3de2bd46995b71623a236a473ee:docs/reports/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2.json" | sha256sum | grep -Fx '92591b4312ea96b3a9d8e3515f8c3ffde3df37e8429c834dfe4ae8fc2d3274ee  -'
git show "f31102d1620a42b549df7c77ea555fe0d634d6da:docs/handoff/P2-SUBSCRIPTION-R5-PACKED-REFRESH-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '95d4182e35da599514cb4fa85dd0527d3684ac8f8927362f55f8b2ee0155c256  -'
git show "f31102d1620a42b549df7c77ea555fe0d634d6da:docs/handoff/artifacts/xgw-p2-subscription-r5-packed-refresh.bundle" | sha256sum | grep -Fx 'f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf  -'
git show "19b25cec7c9006b84f008d159ea03bbef4178eeb:docs/reports/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91.md" | sha256sum | grep -Fx '6bb4e84e58b5cb0a0083f47774a571f2670911d79e815937b04917e141384922  -'
git show "19b25cec7c9006b84f008d159ea03bbef4178eeb:docs/reports/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91.json" | sha256sum | grep -Fx '0d33bb0a4c849abd29a40683731912c6f63209a6698cbe7eaa87a8b36eeb4eaf  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/release_archive_gui.py" | sha256sum | grep -Fx '6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx '4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx 'abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:docs/helpers/gui_dashboard_prefix.py" | sha256sum | grep -Fx 'baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:tests/conftest.py" | sha256sum | grep -Fx '47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx 'b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:src/xgw/watch/panel.py" | sha256sum | grep -Fx '957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:src/xgw/watch/panel.py" | sha256sum | grep -Fx '2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git show "392c53c7b7a6f36992337d1a9aff0b190c01f23a:tests/test_panel.py" | sha256sum | grep -Fx 'f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3  -'

git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4 \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t134')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t74')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row packed 580d2c91702bb183476f72d3f76bd6e6aa898004 132 72
    count_row mobile "$parent" 133 73
    count_row hidden "$code" 134 74
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' 63f6fd58bbe8cbe030cd796416fbe0c40f6dfdb17e86675129b3eed13ce11e8c "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_subscription_prefix.py\nsrc/xgw/watch/panel.py\ntests/test_subscription_pipeline.py')"
git diff --name-only "$parent" "$code" -- "${ship[@]}" >"$pin/delta5"
test "$(cat "$pin/delta5")" = src/xgw/watch/panel.py
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/panel.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$parent" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py tests/test_vpn_ui_dashboard.py tests/test_panel.py tests/test_release_archive_gui.py docs/helpers/release_archive_gui.py tests/conftest.py tests/fixtures/gui/state-work.json docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4  code.bundle
e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b  candidate.tar
a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc  parent.tar
705e0be51656bebc23051c0ed4a9659929d8ee98c6a07e5a0c953d79a72ae7e1  files
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f  delta5
PINS
~~~

Сверьте 24 источника, текущее ТЗ и бандл. delta4 сравнивает R4 и исходный R5. delta5 сравнивает R5 и кандидат. Для ancestry.txt сохраните три строки в порядке packed, mobile, hidden. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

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
copy_input "${XGW_R5_ARCHIVE:?}" candidate.tar.gz d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
copy_input "${XGW_R5_SIDECAR:?}" candidate.sha256 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581
copy_input "${XGW_R4_ARCHIVE:?}" reference.tar.gz d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
copy_input "${XGW_R4_SIDECAR:?}" reference.sha256 cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599
if [[ -n ${PRIOR_DASHBOARD:-} ]]; then
    copy_input "$PRIOR_DASHBOARD" prior-DASHBOARD.xml e7ca80d52e90e4ece06cfe22bd69d1b6ea83597caf91af9968e7a1b7d559a310
fi
if [[ -n ${PRIOR_X11:-} ]]; then
    copy_input "$PRIOR_X11" prior-X11.xml 508a87d2b91dbdc37321b0df3d3cfedc91af55b63ba510d1e6a169755cba3ec9
fi
if [[ -n ${PRIOR_PANEL_STATE:-} ]]; then
    copy_input "$PRIOR_PANEL_STATE" prior-PANEL_STATE.xml 0e715672675aef5507abbdf464581995f54241cd1b60d170972bb38e5b098e3a
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
entries=$(wc -l <input/sources.sha256)
(( entries >= 10 && entries <= 13 ))
printf 'INPUTS=%s MANIFEST=1 TOTAL=%s\n' "$entries" "$((entries + 1))"
sha256sum input/sources.sha256
~~~

Используйте сохранённый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, без установки пакетов. Зафиксируйте UTC и SHA-256 образа до и после. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. Обязательны десять файлов. При наличии добавьте DASHBOARD.xml, X11.xml и PANEL_STATE.xml из отчёта `98bc64d030f0b3de2bd46995b71623a236a473ee`. В sources.sha256 должно быть 10–13 строк. При наличии всех трёх XML это 13 строк и 14 файлов вместе со списком. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки.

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
pin=$(mktemp -d /var/tmp/xgw-subscription-hidden-inventory.XXXXXXXX)
out="$XGW_RESULT_DIR/p2-subscription-hidden-inventory-2026-12-31-392c53c7"
mkdir -m 700 "$out" "$pin"/{candidate,parent,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc "$pin/input/parent.tar" | sha256sum --strict -c -
tar -xf "$pin/input/parent.tar" -C "$pin/parent"
cd "$pin/candidate"
printf '%s  %s\n' b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13 "$pin/parent/tests/test_subscription_pipeline.py" | sha256sum --strict -c -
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
if grep -Fq 'def test_hidden_subscription_stays_out_of_old_inventory(' "$pin/parent/tests/test_subscription_pipeline.py"; then exit 1; fi
printf '%s  %s\n' f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3 tests/test_panel.py | sha256sum --strict -c -
cmp "$pin/parent/tests/test_panel.py" tests/test_panel.py
printf '%s  %s\n' 4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45 docs/helpers/release_subscription_prefix.py | sha256sum --strict -c -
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
from docs.helpers.release_subscription_prefix import prepare, prepare_source, run
from docs.helpers.install_code_readiness import manifest, PACKAGE
sys.path.pop(0)
'
setup="$bootstrap"'
prepare(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
'
driver="$bootstrap"'
raise SystemExit(run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]))
'
mkdir -m 700 "$pin/runtime"
printf '%s  %s\n' 957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956 "$pin/parent/src/xgw/watch/panel.py" | sha256sum --strict -c -
printf '%s  %s\n' 2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d src/xgw/watch/panel.py | sha256sum --strict -c -
printf '%s  %s\n' abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab "$pin/parent/docs/helpers/release_subscription_prefix.py" | sha256sum --strict -c -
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
cmp "$original/src/xgw/watch/panel.py" "$pin/parent/src/xgw/watch/panel.py"
cp -a "$original" "$pin/source"
install -m 0644 src/xgw/watch/panel.py "$pin/source/src/xgw/watch/panel.py"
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
"$test_py" -I -B -c "$check_delta" "$pin/candidate" "$original" "$pin/source" | tee "$pin/manifest-delta.log"
prepare_new="$bootstrap"'
prepare_source(Path(sys.argv[1]), Path(sys.argv[2]))
'
stage_gui updated "$prepare_new" "$pin/candidate" "$pin/source" "$pin/updated"
check_prefix() {
    local label pkg source path part
    for label in r5 updated; do
        pkg="$pin/$label/prefix/opt/xgw/lib/xgw"
        source="$original"
        if [[ $label == updated ]]; then source="$pin/source"; fi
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
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    mkdir -m 700 "$pin/contract-home/$phase" "$pin/runtime/$phase" "$pin/contract-tmp/$phase" || return 2
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home/$phase" \
        XDG_RUNTIME_DIR="$pin/runtime/$phase" TMPDIR="$pin/contract-tmp/$phase" \
        XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "${launcher[@]}" "$test_py" -I -B -c "$driver" "$pin/candidate" "$tree" \
        "$pin/$phase.xml" -o junit_family=xunit1 "$@" 2>&1 | tee "$pin/$phase.log"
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
cmp "$original/src/xgw/watch/panel.py" "$pin/parent/src/xgw/watch/panel.py"
cmp "$pin/source/src/xgw/watch/panel.py" src/xgw/watch/panel.py
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

В CONTROL на исходном R5 ожидаются семь отказов и один успешный случай, RC=1. При полном каталоге с уже удалённым сервером скрытая подписка не возвращается. При неполном каталоге прежний запасной может снова попасть в список. Для живого сервера проверьте старую строку в обоих каталогах. Для мобильного и общего сервера проверьте упоминание скрытой подписки среди источников мобильной группы. При общем отпечатке обычное имя в первой подписке не должно снимать блокировку.

На исправленном варианте проверьте скрытие второй подписки и возврат без изменения каталога. Нужны восемь новых случаев в каждом режиме. Убедитесь, что после скрытия обе группы не содержат ссылок на скрытый источник, в Qt выбран первый источник, после восстановления снова видны обе подписки. Сравните с прежними 30 случаями панели и 60 в X11. В DASHBOARD нужны 136 проверок. Всего 174 уникальных случая. Зафиксируйте отсутствие POST. При сбое сохраните доступные свидетельства и первое расхождение. Диагностика только в VM.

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
    assert "IMPORTS=PREFIX" in (pin / f"{phase}.log").read_text().splitlines()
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
for name, count in (("DASHBOARD", 136), ("X11", 60), ("PANEL_STATE", 30)):
    prior = pin / "input" / f"prior-{name}.xml"
    if not prior.is_file():
        print(f"PRIOR_{name}=NOT_AVAILABLE")
        continue
    old = read(prior, Path.cwd())
    assert len(old) == count and all(v["outcome"] == "passed" for v in old.values())
    expected_keys = set(cases[name]) if name == "DASHBOARD" else set(cases[name]) - hidden
    assert old.keys() == expected_keys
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
for name in environment.txt delta.log manifest-delta.log r5-stage.log updated-stage.log steps.log contract-check.log \
    r5-modules-before.sha256 r5-modules-after.sha256 updated-modules-before.sha256 updated-modules-after.sha256 \
    {CONTROL,PANEL_STATE,DASHBOARD,X11}.{xml,log}; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
exit "$gate_rc"
~~~

При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Проверьте неизменность образа после остановки. Не публикуйте приватные файлы.

## E. Отчёт Flash

Опубликуйте `docs/reports/p2-subscription-hidden-inventory-2026-12-31-392c53c7.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, dashboard_py_sha256, panel_py_sha256 для tests/test_panel.py, pipeline_sha256, parent_pipeline_sha256, driver_sha256, parent_driver_sha256, exporter_sha256, delta_sha256, delta4_sha256, delta5_sha256 и names_sha256. Для src/xgw/watch/panel.py используйте parent_watch_panel_sha256 и watch_panel_sha256. Укажите prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 для предыдущей проверки двух подписок. Привяжите к ней prior_dashboard_sha256, prior_x11_sha256 и prior_panel_state_sha256 при наличии соответствующих XML. Для R2 укажите r2_sha256 `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` по прежнему отчёту. Укажите r4_archive_sha256, r4_sidecar_sha256, r5_archive_sha256, r5_sidecar_sha256, upgrade_sidebar_sha256.

Приведите строки ancestry.txt, хеши образа до и после, окружения, каждого входа, sources.sha256, 19 выходов и SHA256SUMS. Укажите число строк списка источников и число входов со списком. При отсутствии предыдущих XML отметьте NOT_AVAILABLE для соответствующих сравнений. Для каждой фазы сообщите результат, RC, локальные поправки команд и первое отклонение. Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, DELTA_R4, DELTA_R5, PREFIX, CONTROL, PANEL_STATE, DASHBOARD, X11, HIDDEN, PRESS, POPUP, RETRY, PANEL_SWITCH, PRIOR_DASHBOARD, PRIOR_X11, PRIOR_PANEL_STATE, CONTRACT, SHUTDOWN и OVERALL. Для CONTROL укажите число и причины отказов, успешный ключ и соответствие ключей. Для двух временных деревьев укажите SHA-256 списков девяти модулей до и после. Сверьте 636 файлов в каждом префиксе и единственное различие watch/panel.py.

В JSON передайте значения hidden_inventory по каждому ключу отдельно для CONTROL, PANEL_STATE и X11. Для каждого успешного случая приложите hidden_transition. Укажите, когда старая строка отображалась в Qt и когда оставалась только ссылка в мобильной группе. Сверьте восемь пар значений на исправленном варианте и 18 пар panel_switch. Сравните прежние ключи PANEL_STATE 30, DASHBOARD 136, X11 60, текущие 38, 136 и 68. Укажите число уникальных случаев, отсутствие POST, результаты сравнения popup_choice и popup_retry в обоих режимах. Берите данные из гостевого JUnit. Не распространяйте выводы по тестовым каталогам на рабочий шлюз.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом.
