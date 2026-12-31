# ThinkCentre · P2 · Две подписки при смене состава серверов в Qt R5

**Flash · задание `p2-subscription-r5-mobile-mix-2026-12-31-64192ac2` · 31 декабря 2026 года.**

[Проверка Linux-архива](https://github.com/1521572-lang/xgw/blob/19b25cec7c9006b84f008d159ea03bbef4178eeb/docs/reports/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91.md) подтвердила 75 запусков и 41 уникальный случай. В первом проходе я указал чтение SWITCH.log и REFRESH.log раньше их копирования в выходной каталог. Вы перенесли копирование перед сверкой и подтвердили результат чистым повтором. В этом задании все журналы читаются там, где созданы. Сверяйте выходы после копирования.

Владелец видит одну подписку на R2. На стенде R5 проверьте, как Qt показывает обе подписки при 125 записях в первой и одной во второй. Используйте данные панели из тестовой фикстуры. Меняйте долю мобильных серверов и удаляйте последнюю запись из полного каталога второй подписки, пока в снимке ядра остаётся прежний запасной. Проверьте переключение в обе стороны из закрытого списка и сохранение выбранного источника при обновлении.

**Границы.** Только Flash. На ThinkCentre разрешены операции Git, сверка SHA и временные файлы для переноса в VM. Запуск Qt, сбор сигналов, диагностику и сверку XML выполняйте только в одноразовой Ubuntu 24.04 amd64 без сети, обычным пользователем. Для каждого архива используйте отдельное временное дерево. Рабочий шлюз, конфигурацию, подписки, БД и журналы не трогайте. Не запускайте CI, службы, наблюдение, строгий допуск, установку на шлюз, откат, выпуск или слияние. Установка R5 требует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `64192ac2ea8c403872dfead09a3b854fb23ca4f9` |
| Родитель | `580d2c91702bb183476f72d3f76bd6e6aa898004` |
| Ref | `refs/heads/codex/subscription-r5-mobile-mix-20261231` |
| SHA-256 бандла | `88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4` |
| candidate.tar | `a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc` |
| parent.tar | `88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b` |
| files | `c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38` |
| test_subscription_pipeline.py · родитель | `8248057b6bf76055c1c4c48703e4c189d1f75717ec575ed7799e90bfc697b8ce` |
| test_subscription_pipeline.py · кандидат | `b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13` |
| test_vpn_ui_dashboard.py | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` |
| test_panel.py | `f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3` |
| release_subscription_prefix.py | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` |
| release_handoff_bundle.py | `644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Отчёт о проверке архива | `19b25cec7c9006b84f008d159ea03bbef4178eeb` |
| MD | `6bb4e84e58b5cb0a0083f47774a571f2670911d79e815937b04917e141384922` |
| JSON | `0d33bb0a4c849abd29a40683731912c6f63209a6698cbe7eaa87a8b36eeb4eaf` |
| Отчёт Qt для сравнения ключей | `71aed928d0405fd816f6ff19c0916f2026f22dd8` |
| MD · Qt | `bdf8085d07850a788d0354cc8aaaa050e57d3fff834e61fc2c0020beec21f79a` |
| JSON · Qt | `073595b90e0c679e4f53eecf7ec28f7133f66767d1535dbdb7b0c4e56f129b3e` |
| DASHBOARD.xml | `bf1d2cb6c5854cb528440657e6c8d2c87c33b61b285d2b79a4ae53d316fd43da` |
| X11.xml | `dcf75210c8817e917bb12998880c01f413963cbc0854ea21aec67c4be4bb62b2` |
| PANEL_STATE.xml | `94b38bbc8ee5d4ab0f5ab645d38543ca64fe0768c643032a190669dde6183567` |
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
code=64192ac2ea8c403872dfead09a3b854fb23ca4f9
parent=580d2c91702bb183476f72d3f76bd6e6aa898004
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r5-mobile-mix-20261231
card=docs/handoff/P2-SUBSCRIPTION-R5-MOBILE-MIX-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p2-subscription-r5-mobile-mix.bundle
pin=$(mktemp -d /var/tmp/xgw-r5-mobile-mix.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p2-subscription-r5-mobile-mix-2026-12-31-64192ac2' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2.{md,json})"
test "$(git rev-parse "$task^")" = 19b25cec7c9006b84f008d159ea03bbef4178eeb
test "$(git rev-parse "$task^^")" = aef2079d53a66edfaedacf28dfdc242a583f2ca7
test "$(git rev-parse "$task^^^")" = f31102d1620a42b549df7c77ea555fe0d634d6da
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx '88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-r5-packed-refresh-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r5-packed-refresh-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "f31102d1620a42b549df7c77ea555fe0d634d6da:docs/handoff/P2-SUBSCRIPTION-R5-PACKED-REFRESH-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '95d4182e35da599514cb4fa85dd0527d3684ac8f8927362f55f8b2ee0155c256  -'
git show "f31102d1620a42b549df7c77ea555fe0d634d6da:docs/handoff/artifacts/xgw-p2-subscription-r5-packed-refresh.bundle" | sha256sum | grep -Fx 'f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf  -'
git show "19b25cec7c9006b84f008d159ea03bbef4178eeb:docs/reports/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91.md" | sha256sum | grep -Fx '6bb4e84e58b5cb0a0083f47774a571f2670911d79e815937b04917e141384922  -'
git show "19b25cec7c9006b84f008d159ea03bbef4178eeb:docs/reports/p2-subscription-r5-packed-refresh-2026-12-31-580d2c91.json" | sha256sum | grep -Fx '0d33bb0a4c849abd29a40683731912c6f63209a6698cbe7eaa87a8b36eeb4eaf  -'
git show "dd3b43f640f4eae5f01921fcedc2df84690338b9:docs/handoff/P2-SUBSCRIPTION-R5-POPUP-IMPORT-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '509d3296ad6fe3142e294a1ae394befa571bb8f5d3d0d4243ab2f5fcd63c6d32  -'
git show "dd3b43f640f4eae5f01921fcedc2df84690338b9:docs/handoff/artifacts/xgw-p2-subscription-r5-popup-import.bundle" | sha256sum | grep -Fx 'd93c26585b1439704e757ffb93e289151c82cd3295c64b15f33934c37af86e4c  -'
git show "71aed928d0405fd816f6ff19c0916f2026f22dd8:docs/reports/p2-subscription-r5-popup-import-2026-12-31-68413ab0.md" | sha256sum | grep -Fx 'bdf8085d07850a788d0354cc8aaaa050e57d3fff834e61fc2c0020beec21f79a  -'
git show "71aed928d0405fd816f6ff19c0916f2026f22dd8:docs/reports/p2-subscription-r5-popup-import-2026-12-31-68413ab0.json" | sha256sum | grep -Fx '073595b90e0c679e4f53eecf7ec28f7133f66767d1535dbdb7b0c4e56f129b3e  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/release_archive_gui.py" | sha256sum | grep -Fx '6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx 'abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:docs/helpers/gui_dashboard_prefix.py" | sha256sum | grep -Fx 'baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:tests/conftest.py" | sha256sum | grep -Fx '47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:tests/fixtures/gui/state-work.json" | sha256sum | grep -Fx '3164a37896c09f8dada19f13d3b65a53045d650d28a7606f5d6e50f0926e2a0b  -'
git show "580d2c91702bb183476f72d3f76bd6e6aa898004:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '8248057b6bf76055c1c4c48703e4c189d1f75717ec575ed7799e90bfc697b8ce  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx 'b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "d922e198b1f341eff357be49e0a46b0bc986be4d:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:tests/test_panel.py" | sha256sum | grep -Fx 'f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3  -'

git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4 \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t133')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t73')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row import 68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc 131 71
    count_row packed "$parent" 132 72
    count_row mobile "$code" 133 73
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' 93a1b53f6486019131561c880c95b8ce486da66db8c4dcb8a3dfb0dd1bc47165 "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'tests/test_subscription_pipeline.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$code" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py docs/helpers/release_subscription_prefix.py tests/test_vpn_ui_dashboard.py tests/test_panel.py tests/test_release_archive_gui.py docs/helpers/release_archive_gui.py tests/conftest.py tests/fixtures/gui/state-work.json docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4  code.bundle
a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc  candidate.tar
88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b  parent.tar
c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
PINS
~~~

Сверьте 24 источника, текущее ТЗ и бандл. Для ancestry.txt сохраните три строки в порядке import, packed, mobile. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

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
if [[ -n ${PRIOR_PANEL_STATE:-} ]]; then
    copy_input "$PRIOR_PANEL_STATE" prior-PANEL_STATE.xml 94b38bbc8ee5d4ab0f5ab645d38543ca64fe0768c643032a190669dde6183567
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
entries=$(wc -l <input/sources.sha256)
(( entries >= 9 && entries <= 12 ))
printf 'INPUTS=%s MANIFEST=1 TOTAL=%s\n' "$entries" "$((entries + 1))"
sha256sum input/sources.sha256
~~~

Используйте сохранённый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, без установки пакетов. Зафиксируйте UTC и SHA-256 образа до и после. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. Обязательны девять файлов. При наличии добавьте DASHBOARD.xml, X11.xml и PANEL_STATE.xml из отчёта `71aed928d0405fd816f6ff19c0916f2026f22dd8`. В sources.sha256 должно быть 9–12 строк. При наличии всех трёх XML это 12 строк и 13 файлов вместе со списком. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки.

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
pin=$(mktemp -d /var/tmp/xgw-r5-mobile-mix.XXXXXXXX)
out="$XGW_RESULT_DIR/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2"
mkdir -m 700 "$out" "$pin"/{candidate,parent,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b "$pin/input/parent.tar" | sha256sum --strict -c -
tar -xf "$pin/input/parent.tar" -C "$pin/parent"
cd "$pin/candidate"
printf '%s  %s\n' 8248057b6bf76055c1c4c48703e4c189d1f75717ec575ed7799e90bfc697b8ce "$pin/parent/tests/test_subscription_pipeline.py" | sha256sum --strict -c -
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
printf '%s  %s\n' b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13 tests/test_subscription_pipeline.py | sha256sum --strict -c -
cmp "$pin/parent/tests/test_vpn_ui_dashboard.py" tests/test_vpn_ui_dashboard.py
grep -Fq 'def test_panel_switch_keeps_both_subscriptions(' tests/test_subscription_pipeline.py
if grep -Fq 'def test_panel_switch_keeps_both_subscriptions(' "$pin/parent/tests/test_subscription_pipeline.py"; then exit 1; fi
printf '%s  %s\n' f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3 tests/test_panel.py | sha256sum --strict -c -
cmp "$pin/parent/tests/test_panel.py" tests/test_panel.py
printf '%s  %s\n' abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab docs/helpers/release_subscription_prefix.py | sha256sum --strict -c -
printf '%s  %s\n' a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd vpn_ui/xgw/sidebar.py | sha256sum --strict -c -
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/reference.tar.gz" --previous-sha256 d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee \
    --archive "$pin/input/candidate.tar.gz" --sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --source "$pin/candidate" vpn_ui/xgw/sidebar.py | tee "$pin/delta.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/delta.log"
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
mkdir -m 700 "$pin/runtime"
stage() {
    local label=$1 name=$2 digest=$3 tree=$4
    timeout -k 15s 8m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home" \
        TMPDIR="$pin/contract-tmp" XDG_RUNTIME_DIR="$pin/runtime" \
        "$test_py" -I -B -c "$setup" "$pin/$tree" "$pin/input/$name.tar.gz" "$digest" "$pin/$label" \
        2>&1 | tee "$pin/$label-stage.log"
    grep -Fx PREFIX=PASS "$pin/$label-stage.log"
    grep -Fx 'MANIFEST=MATCH FILES=636' "$pin/$label-stage.log"
    cmp "$pin/$tree/tests/test_vpn_ui_dashboard.py" "$pin/$label/checks/tests/test_vpn_ui_dashboard.py"
    cmp "$pin/$tree/tests/test_panel.py" "$pin/$label/checks/tests/test_panel.py"
    cmp "$pin/$tree/tests/test_subscription_pipeline.py" "$pin/$label/checks/tests/test_subscription_pipeline.py"
}
stage r4 reference d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee candidate
stage parent-r5 candidate d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 parent
stage r5 candidate d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 candidate
check_prefix() {
    local label pkg path part
    for label in r4 parent-r5 r5; do
        pkg="$pin/$label/prefix/opt/xgw/lib/xgw"
        for path in model.py watch/panel.py gui/listing.py gui/pages.py watch/status.py; do
            cmp "$pkg/$path" "$pin/$label/unpacked/xgw/src/xgw/$path"
        done
        for part in backend catalog overview sidebar; do
            cmp "$pkg/_desktop/vpn_ui/xgw/$part.py" "$pin/$label/unpacked/xgw/vpn_ui/xgw/$part.py"
        done
        (
            cd "$pkg"
            sha256sum model.py watch/panel.py gui/{listing,pages}.py watch/status.py _desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py
        ) >"$pin/$label-modules-${1:?}.sha256"
    done
    printf '%s  %s\n' 9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16 "$pin/r4/prefix/opt/xgw/lib/xgw/_desktop/vpn_ui/xgw/sidebar.py" | sha256sum --strict -c -
    printf '%s  %s\n' a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd "$pin/r5/prefix/opt/xgw/lib/xgw/_desktop/vpn_ui/xgw/sidebar.py" | sha256sum --strict -c -
    cmp "$pin/parent-r5-modules-$1.sha256" "$pin/r5-modules-$1.sha256"
    cmp <(grep -vF 'vpn_ui/xgw/sidebar.py' "$pin/r4-modules-$1.sha256") \
        <(grep -vF 'vpn_ui/xgw/sidebar.py' "$pin/r5-modules-$1.sha256")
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
record CONTROL "$pin/r4" offscreen "$mix"
record PARENT "$pin/parent-r5" offscreen "$pipeline"
record PANEL_STATE "$pin/r5" offscreen "$pipeline"
record DASHBOARD "$pin/r5" offscreen "$dashboard"
record X11 "$pin/r5" xcb "$pipeline" "$dashboard::test_subscription_input_reaches_second_catalog" \
    "${switches[@]}" "$press" "$popup"
check_prefix after
for label in r4 parent-r5 r5; do
    cmp "$pin/$label-modules-before.sha256" "$pin/$label-modules-after.sha256"
    cmp tests/test_vpn_ui_dashboard.py "$pin/$label/checks/tests/test_vpn_ui_dashboard.py"
    cmp tests/test_panel.py "$pin/$label/checks/tests/test_panel.py"
    tree=candidate
    if [[ $label == parent-r5 ]]; then tree=parent; fi
    cmp "$pin/$tree/tests/test_subscription_pipeline.py" "$pin/$label/checks/tests/test_subscription_pipeline.py"
done
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

В CONTROL на R4 ожидаются 18 отказов с AttributeError для other_subscription, RC=1. На R5 проверьте 12 случаев родителя, 30 PANEL_STATE, 136 DASHBOARD и 60 X11. Должны совпасть 12 ключей родителя и прежних проверок панели. На кандидате нужны 18 новых ключей в каждом режиме. Вместе с DASHBOARD это 166 уникальных случаев.

Для первой подписки проверьте три состава из 125 записей. При 0, 110 и 125 мобильных строках ожидаются 125, 15 и 0 обычных серверов, из них 15, 15 и 0 ответивших. Для второй проверьте живую запись, только мобильную и удалённую из полного каталога при сохранённом запасном в снимке ядра. В последнем случае сервер должен исчезнуть из обоих фильтров, а подписка остаться в выборе. Проверьте раздельный счётчик мобильной группы и запрет выбора её строк. В обоих режимах выбирайте вторую подписку мышью и клавиатурой без открытия списка. После обновления первая должна оставаться доступной, вторая должна сохранять выбор, а её список должен обновиться. Вернитесь к первой. Убедитесь, что вторая снова видна. Подтвердите отсутствие POST.

В гостевом JUnit проверьте по 18 записей panel_switch. В каждом случае нужны числа обычных и мобильных серверов, число видимых строк при первом показе, после переключения, после обновления и при возврате, порядок смены источника и итоговый источник. В предыдущих сценариях открытого списка проверьте по восемь popup_choice и шесть popup_retry в каждом режиме. При сбое зафиксируйте первое расхождение, ключ и доступные свойства. Диагностика только в VM.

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
expected_rc = {"CONTROL": 1, "PARENT": 0, "PANEL_STATE": 0, "DASHBOARD": 0, "X11": 0}
steps = (pin / "steps.log").read_text().splitlines()
print("STEPS", steps)
assert steps == [f"{key} RC={value}" for key, value in expected_rc.items()], steps
cases = {key: read(pin / f"{key}.xml", Path.cwd()) for key in expected_rc}
for phase, rows in cases.items():
    exceptions = {key: row["outcome"] for key, row in rows.items() if row["outcome"] != "passed"}
    print(phase, "TOTAL", len(rows), "NON_PASS", exceptions)
for phase, count in (("CONTROL", 18), ("PARENT", 12), ("PANEL_STATE", 30), ("DASHBOARD", 136), ("X11", 60)):
    rows = cases[phase]
    assert len(rows) == count
    assert all(v["outcome"] == ("failure" if phase == "CONTROL" else "passed") for v in rows.values())
    assert "IMPORTS=PREFIX" in (pin / f"{phase}.log").read_text().splitlines()
errors = list(ET.parse(pin / "CONTROL.xml").iter("failure"))
assert len(errors) == 18
assert all("AttributeError" in failure.get("message", "") + "".join(failure.itertext())
           and "other_subscription" in failure.get("message", "") + "".join(failure.itertext())
           for failure in errors)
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
assert len(mix) == 18 and cases["CONTROL"].keys() == mix
assert cases["PARENT"].keys() == cases["PANEL_STATE"].keys() - mix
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
assert len(cases["DASHBOARD"].keys() | cases["PANEL_STATE"].keys() | cases["X11"].keys()) == 166
print("PANEL_SWITCH=PASS CASES=18 PER_BACKEND=18 CONTROL=18")
for name, count in (("DASHBOARD", 136), ("X11", 42), ("PANEL_STATE", 12)):
    prior = pin / "input" / f"prior-{name}.xml"
    if not prior.is_file():
        print(f"PRIOR_{name}=NOT_AVAILABLE")
        continue
    old = read(prior, Path.cwd())
    assert len(old) == count and all(v["outcome"] == "passed" for v in old.values())
    expected_keys = set(cases[name]) if name == "DASHBOARD" else set(cases[name]) - mix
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
print("CONTRACT=PASS DASHBOARD=136 PANEL_STATE=30 X11=60 UNIQUE=166")
PY
for name in environment.txt delta.log r4-stage.log parent-r5-stage.log r5-stage.log steps.log contract-check.log \
    r4-modules-before.sha256 r4-modules-after.sha256 parent-r5-modules-before.sha256 parent-r5-modules-after.sha256 \
    r5-modules-before.sha256 r5-modules-after.sha256 \
    {CONTROL,PARENT,PANEL_STATE,DASHBOARD,X11}.{xml,log}; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
exit "$gate_rc"
~~~

При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Проверьте неизменность образа после остановки. Не публикуйте приватные файлы.

## E. Отчёт Flash

Опубликуйте `docs/reports/p2-subscription-r5-mobile-mix-2026-12-31-64192ac2.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, dashboard_py_sha256, parent_dashboard_sha256, panel_py_sha256, pipeline_sha256, parent_pipeline_sha256, driver_sha256, exporter_sha256, delta_sha256, delta4_sha256 и names_sha256. Укажите prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 для проверки архива. Для предыдущей проверки Qt укажите prior_qt_report_sha, prior_qt_report_md_sha256 и prior_qt_report_json_sha256. Привяжите к ней prior_dashboard_sha256, prior_x11_sha256 и prior_panel_state_sha256 при наличии соответствующих XML. Для R2 укажите r2_sha256 `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` по прежнему отчёту. Укажите r4_archive_sha256, r4_sidecar_sha256, r5_archive_sha256, r5_sidecar_sha256, reference_sidebar_sha256 и upgrade_sidebar_sha256.

Приведите строки ancestry.txt, хеши образа до и после, окружения, каждого входа, sources.sha256, 23 выходов и SHA256SUMS. Укажите число строк списка источников и число входов со списком. При отсутствии предыдущих XML отметьте NOT_AVAILABLE для соответствующих сравнений. Для каждой фазы сообщите результат, RC, локальные поправки команд и первое отклонение. Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, DELTA_R4, PREFIX, CONTROL, PARENT, PANEL_STATE, DASHBOARD, X11, PRESS, POPUP, RETRY, PANEL_SWITCH, PRIOR_DASHBOARD, PRIOR_X11, PRIOR_PANEL_STATE, CONTRACT, SHUTDOWN и OVERALL. Для CONTROL укажите причину всех ожидаемых отказов и соответствие ключей. Для трёх временных деревьев укажите SHA-256 списков девяти модулей до и после.

В JSON передайте значения panel_switch по каждому ключу отдельно для PANEL_STATE и X11. Укажите совпадение 18 пар, число уникальных случаев и число POST. Сравните прежние ключи PANEL_STATE 12, DASHBOARD 136, X11 42, текущие 30, 136 и 60. Для двух режимов укажите отдельно popup_choice и popup_retry по каждому ключу и результаты сверки с прежним отчётом. Берите данные из гостевого JUnit. Укажите, что удалось установить для синтетических каталогов и что осталось неизвестным по R2.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом.
