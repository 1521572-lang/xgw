# ThinkCentre · P1 · Передача R6 из VM и возврат первой подписки

**Flash · задание `p1-subscription-r6-transfer-2026-12-31-12befc2e` · 31 декабря 2026 года.**

[Отчёт по R6](https://github.com/1521572-lang/xgw/blob/1bcba30cb138dff07f58e70d55f0c236144e8f1a/docs/reports/p1-subscription-panel-archive-2026-12-31-a403ef1c.md) подтвердил две одинаковые сборки и 174 уникальных случая. Архивы остались в гостевом временном каталоге, поэтому после выключения их повторно собрали на хосте. Для передачи используйте именно архив, который проверили в VM. Соберите его один раз в новой VM, сверяйте с принятой парой R6 и перенесите её на диск результатов из гостя. Заодно проверьте шесть новых сценариев возврата первой подписки при выбранной второй. В обоих режимах проверяйте 38 прежних случаев из того же файла и шесть новых.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA и временные файлы для переноса в VM и обратно. Сборку, распаковку, подготовку временной установки, проверки, диагностику и сверку XML выполняйте только в одноразовой Ubuntu 24.04 amd64 без сети обычным пользователем. На хосте не запускайте сборку, даже для восстановления файлов. Если пара не попала на диск результатов, отметьте EXPORT=BLOCKED. Рабочий шлюз, конфигурацию, подписки, БД и журналы не трогайте. Не запускайте CI, службы, наблюдение, строгий допуск, установку на шлюз, откат, выпуск или слияние. Установка R6 требует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `12befc2e273f3b82f8948e229f126dfdbf68a2a8` |
| Родитель | `a403ef1c355bc9d479f0a18e4246342166754958` |
| Ref | `refs/heads/codex/subscription-r6-transfer-20261231` |
| SHA-256 бандла | `76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b` |
| candidate.tar | `5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0` |
| parent.tar | `24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b` |
| files | `2a44a7fccbb0f02fcb08f303394ba6c57c76a23fb6f81f122507c20d21528edb` |
| release_subscription_prefix.py · родитель | `5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62` |
| release_subscription_prefix.py · кандидат | `a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d` |
| test_subscription_pipeline.py · родитель | `4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965` |
| test_subscription_pipeline.py · кандидат | `60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751` |
| src/xgw/watch/panel.py | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` |
| Список девяти модулей R6 | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| R6 · 2 233 108 байт | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| Sidecar R6 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| Linux v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| release_repack.py | `84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508` |
| build_release.py | `0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Отчёт о двух сборках R6 | `1bcba30cb138dff07f58e70d55f0c236144e8f1a` |
| MD | `cdd0b95e19a91062d5741134d9e682caa3c098881241792f6a3695b7da9cc749` |
| JSON | `64a2126346ed507682d93feb4be0225fcd31e773dfa2dbb1d8fb2cccba69f88b` |
| PANEL_STATE.xml | `579d3950a5a92b2b6137d527885e31750da5e0b6e26557aa5692128cf6d29ec9` |
| X11.xml | `da92b253d73011088240951108945903ad002221084418bbdefaef8d3cbd32b4` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=12befc2e273f3b82f8948e229f126dfdbf68a2a8
parent=a403ef1c355bc9d479f0a18e4246342166754958
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r6-transfer-20261231
card=docs/handoff/P1-SUBSCRIPTION-R6-TRANSFER-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-r6-transfer.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-r6-transfer.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "64192ac2ea8c403872dfead09a3b854fb23ca4f9" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-r6-transfer-2026-12-31-12befc2e' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.{md,json})"
test "$(git rev-parse "$task^")" = 1bcba30cb138dff07f58e70d55f0c236144e8f1a
test "$(git rev-parse "$task^^")" = 58dbeb68f30a092ec4a7bcf04d0177bcf67ef177
test "$(git rev-parse "$task^^^")" = 4ae572f282da9ae1b75f0931ecc7b115b2f89e55
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx '76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-panel-archive-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-panel-archive-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "4ae572f282da9ae1b75f0931ecc7b115b2f89e55:docs/handoff/P1-SUBSCRIPTION-PANEL-ARCHIVE-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '97c94e9e88ce5ce55cf0d9eb2733375a52b33c910015450e513155fc3373fb3c  -'
git show "4ae572f282da9ae1b75f0931ecc7b115b2f89e55:docs/handoff/artifacts/xgw-p1-subscription-panel-archive.bundle" | sha256sum | grep -Fx 'ed5a073a55c6ccaa9be48d721b18fc86ba776a9e6e9772b53cfaf390f8320d5f  -'
git show "1bcba30cb138dff07f58e70d55f0c236144e8f1a:docs/reports/p1-subscription-panel-archive-2026-12-31-a403ef1c.md" | sha256sum | grep -Fx 'cdd0b95e19a91062d5741134d9e682caa3c098881241792f6a3695b7da9cc749  -'
git show "1bcba30cb138dff07f58e70d55f0c236144e8f1a:docs/reports/p1-subscription-panel-archive-2026-12-31-a403ef1c.json" | sha256sum | grep -Fx '64a2126346ed507682d93feb4be0225fcd31e773dfa2dbb1d8fb2cccba69f88b  -'
git show "7e6ec0e80e0508761290db668b50129c74408678:docs/handoff/P2-SUBSCRIPTION-HIDDEN-INVENTORY-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '2a4f7374acf46a064dbd946346d53e3916ee4a5e54d509ae4ac05f2a46d06354  -'
git show "7e6ec0e80e0508761290db668b50129c74408678:docs/handoff/artifacts/xgw-p2-subscription-hidden-inventory.bundle" | sha256sum | grep -Fx 'f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4  -'
git show "cdeea4970c7f9ce50935acd301249f964c01f265:docs/reports/p2-subscription-hidden-inventory-2026-12-31-392c53c7.md" | sha256sum | grep -Fx '34a0e2cb4ea1964ba6a5f7728786ffa9f539e4bccf14c8b5ba4a84f50497863e  -'
git show "cdeea4970c7f9ce50935acd301249f964c01f265:docs/reports/p2-subscription-hidden-inventory-2026-12-31-392c53c7.json" | sha256sum | grep -Fx '92c5012b4a44d770117dd69c368d609c87369a54d2ea9419efa15983975cd3cb  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:docs/helpers/release_archive_gui.py" | sha256sum | grep -Fx '6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx 'a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx '5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:docs/helpers/gui_dashboard_prefix.py" | sha256sum | grep -Fx 'baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751  -'
git show "64192ac2ea8c403872dfead09a3b854fb23ca4f9:src/xgw/watch/panel.py" | sha256sum | grep -Fx '957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:src/xgw/watch/panel.py" | sha256sum | grep -Fx '2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:tests/test_panel.py" | sha256sum | grep -Fx 'f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:docs/helpers/release_repack.py" | sha256sum | grep -Fx '84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508  -'
git show "12befc2e273f3b82f8948e229f126dfdbf68a2a8:packaging/build_release.py" | sha256sum | grep -Fx '0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26  -'
git show "a403ef1c355bc9d479f0a18e4246342166754958:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965  -'
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t136')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t76')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row hidden 392c53c7b7a6f36992337d1a9aff0b190c01f23a 134 74
    count_row archive "$parent" 135 75
    count_row transfer "$code" 136 76
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' 5a238ceabf0a30387271ead4968a50713281b750d667c3710de7e564281e21c4 "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_subscription_prefix.py\ntests/test_subscription_pipeline.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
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
76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b  code.bundle
5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0  candidate.tar
24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b  parent.tar
2a44a7fccbb0f02fcb08f303394ba6c57c76a23fb6f81f122507c20d21528edb  files
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f  delta5
PINS
~~~

Сверьте 24 источника, текущее ТЗ и бандл. delta4 сравнивает R4 и исходный R5. delta5 сравнивает R5 и кандидат. Для ancestry.txt сохраните три строки в порядке hidden, archive, transfer. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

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
if [[ -n ${PRIOR_X11:-} ]]; then
    copy_input "$PRIOR_X11" prior-X11.xml da92b253d73011088240951108945903ad002221084418bbdefaef8d3cbd32b4
fi
if [[ -n ${PRIOR_PANEL_STATE:-} ]]; then
    copy_input "$PRIOR_PANEL_STATE" prior-PANEL_STATE.xml 579d3950a5a92b2b6137d527885e31750da5e0b6e26557aa5692128cf6d29ec9
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
entries=$(wc -l <input/sources.sha256)
(( entries >= 7 && entries <= 9 ))
printf 'INPUTS=%s MANIFEST=1 TOTAL=%s\n' "$entries" "$((entries + 1))"
sha256sum input/sources.sha256
~~~

Используйте сохранённый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, без установки пакетов. Зафиксируйте UTC и SHA-256 образа до и после. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. Обязательны семь файлов. При наличии добавьте X11.xml и PANEL_STATE.xml из отчёта `1bcba30cb138dff07f58e70d55f0c236144e8f1a`. В sources.sha256 должно быть 7–9 строк. При наличии обоих XML это 9 строк и 10 файлов вместе со списком. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки.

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
pin=$(mktemp -d /var/tmp/xgw-subscription-r6-transfer.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-r6-transfer-2026-12-31-12befc2e"
mkdir -m 700 "$out" "$pin"/{candidate,parent,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0 "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b "$pin/input/parent.tar" | sha256sum --strict -c -
tar -xf "$pin/input/parent.tar" -C "$pin/parent"
cd "$pin/candidate"
printf '%s  %s\n' 4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965 "$pin/parent/tests/test_subscription_pipeline.py" | sha256sum --strict -c -
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$pin/input/baseline.tar.gz" \
    84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508 docs/helpers/release_repack.py \
    0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26 packaging/build_release.py \
    a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d docs/helpers/release_subscription_prefix.py \
    5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62 "$pin/parent/docs/helpers/release_subscription_prefix.py" \
    60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751 tests/test_subscription_pipeline.py \
    2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d src/xgw/watch/panel.py \
    fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b tests/test_vpn_ui_dashboard.py \
    f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3 tests/test_panel.py | sha256sum --strict -c -
cmp "$pin/parent/src/xgw/watch/panel.py" src/xgw/watch/panel.py
grep -Fq 'def test_first_subscription_returns_without_stealing_selection(' tests/test_subscription_pipeline.py
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2210773
readonly archive_name=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
readonly r6="$pin/build/$archive_name"
readonly r6_sum=4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
readonly side_sum=5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849
env -i HOME="$pin/contract-home" TMPDIR="$pin/contract-tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
    timeout -k 10s 5m /usr/bin/python3 -I -B docs/helpers/release_repack.py \
    --baseline "$pin/input/baseline.tar.gz" --output "$pin/build" >"$pin/repack.log" 2>&1
verify_archive() {
    local archive=$1
    test "$(stat -c %s "$archive")" = 2233108
    printf '%s  %s\n' "$r6_sum" "$archive" "$side_sum" "$archive.sha256" | sha256sum --strict -c -
    printf '%s  %s\n' "$r6_sum" "$archive_name" | cmp - "$archive.sha256"
}
verify_archive "$r6"
printf 'REPACK=PASS SHA256=%s BYTES=2233108\n' "$r6_sum"
bootstrap='
from pathlib import Path
import sys
sys.path.insert(0, sys.argv.pop(1))
from docs.helpers.release_subscription_prefix import prepare, run, export_archive
sys.path.pop(0)
'
setup="$bootstrap"'
prepare(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
'
driver="$bootstrap"'
raise SystemExit(run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[4:], panel_sha256=sys.argv[3]))
'
mkdir -m 700 "$pin/runtime"
timeout -k 15s 8m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home" \
    TMPDIR="$pin/contract-tmp" XDG_RUNTIME_DIR="$pin/runtime" \
    "$test_py" -I -B -c "$setup" "$pin/candidate" "$r6" "$r6_sum" "$pin/updated" 2>&1 | tee "$pin/stage.log"
grep -Fx PREFIX=PASS "$pin/stage.log"
grep -Fx 'MANIFEST=MATCH FILES=636' "$pin/stage.log"
check_prefix() {
    local pkg="$pin/updated/prefix/opt/xgw/lib/xgw" fixture
    for fixture in test_vpn_ui_dashboard.py test_panel.py test_subscription_pipeline.py; do
        cmp "$pin/candidate/tests/$fixture" "$pin/updated/checks/tests/$fixture"
    done
    cmp src/xgw/watch/panel.py "$pin/updated/unpacked/xgw/src/xgw/watch/panel.py"
    cmp src/xgw/watch/panel.py "$pkg/watch/panel.py"
    (
        cd "$pkg"
        sha256sum model.py watch/panel.py gui/{listing,pages}.py watch/status.py _desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py
    ) >"$pin/r6-modules-$1.sha256"
    printf '%s  %s\n' 8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56 "$pin/r6-modules-$1.sha256" | sha256sum --strict -c -
}
check_prefix before
run_suite() (
    phase=$1 tree=$2 platform=$3
    shift 3
    panel_hash=2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d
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
record OFFSCREEN "$pin/updated" offscreen tests/test_subscription_pipeline.py
record X11 "$pin/updated" xcb tests/test_subscription_pipeline.py
check_prefix after
cmp "$pin/r6-modules-before.sha256" "$pin/r6-modules-after.sha256"
verify_archive "$r6"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

## D. Сверка и возврат архива

В той же VM выполните следующий блок. Проверки отрицательных случаев используют временный каталог. Запишите результаты даже при отказе. При ошибке сохраните доступные свидетельства и первое расхождение, штатно завершите гостя. Передача возможна только после успешной сверки обоих режимов.

~~~bash
set -euo pipefail
cd "$pin/candidate"
gate_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' 2>&1 | tee "$pin/contract-check.log" || gate_rc=$?
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
assert (pin / "steps.log").read_text().splitlines() == ["OFFSCREEN RC=0", "X11 RC=0"]
prefix = "test_subscription_pipeline::"
expected = {
    "test_panel_state_reaches_second_subscription": 8,
    "test_second_subscription_survives_filter_and_refresh": 4,
    "test_panel_switch_keeps_both_subscriptions": 18,
    "test_hidden_subscription_stays_out_of_old_inventory": 8,
    "test_first_subscription_returns_without_stealing_selection": 6,
}
properties = {"panel_switch", "hidden_inventory", "hidden_transition", "first_return"}

def collect(path):
    rows = read(path, Path.cwd())
    assert all(row["outcome"] == "passed" for row in rows.values())
    result = {}
    for case in ET.parse(path).iter("testcase"):
        key = case.get("classname") + "::" + case.get("name")
        if not key.startswith(prefix):
            continue
        props = {}
        for prop in case.findall("./properties/property"):
            name = prop.get("name")
            if name in properties:
                assert name not in props
                props[name] = json.loads(prop.get("value"))
        result[key] = props
    return rows, result

results = {}
for phase, previous, count in (("OFFSCREEN", "PANEL_STATE", 38), ("X11", "X11", 68)):
    lines = (pin / f"{phase}.log").read_text().splitlines()
    assert "IMPORTS=PREFIX" in lines
    assert [line for line in lines if line.startswith("PANEL=PREFIX ")] == [
        "PANEL=PREFIX SHA256=2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d"
    ] * 2
    rows, current = collect(pin / f"{phase}.xml")
    assert len(rows) == len(current) == 44
    for test, number in expected.items():
        assert sum(key.startswith(prefix + test + "[") for key in current) == number
    previous_path = pin / "input" / f"prior-{previous}.xml"
    if previous_path.is_file():
        prior_rows, prior = collect(previous_path)
        assert len(prior_rows) == count and len(prior) == 38
        assert prior == {key: props for key, props in current.items() if "first_return" not in props}
        print(f"PRIOR_{previous}=PASS PIPELINE=38 TOTAL={count}")
    else:
        print(f"PRIOR_{previous}=NOT_AVAILABLE")
    results[phase] = current
    print(f"{phase}=PASS CASES=44 PANEL_IMPORT=2")

assert results["OFFSCREEN"] == results["X11"]
observed = results["OFFSCREEN"]
assert sum("panel_switch" in props for props in observed.values()) == 18
assert sum("hidden_inventory" in props and "hidden_transition" in props for props in observed.values()) == 8
first = {key.rsplit("[", 1)[-1][:-1]: value["first_return"]
         for key, value in observed.items() if "first_return" in value}
assert set(first) == {f"{reply}-{count}" for count in (0, 110, 125) for reply in ("live", "mobile")}
for key, actual in sorted(first.items()):
    reply, count = key.split("-")
    mobile = int(reply == "mobile")
    assert actual == {
        "backup_rows": 1 - mobile, "main_rows": min(15, 125 - int(count)),
        "mobile": [mobile, int(count) + mobile], "sources": [1, 2], "chosen": "sub:main",
    }
    print("FIRST_RETURN", key, json.dumps(actual, sort_keys=True))
print("CONTRACT=PASS UNIQUE=44 OLD=38 NEW=6 PANEL_SWITCH=18 HIDDEN=8 PAIRS=44")
PY

for name in environment.txt repack.log stage.log steps.log contract-check.log \
    r6-modules-before.sha256 r6-modules-after.sha256 {OFFSCREEN,X11}.{xml,log}; do
    install -m 0400 "$pin/$name" "$out/$name"
done
test "$gate_rc" = 0
export_check="$bootstrap"'
archive, checksum, root, result = sys.argv[1:]
archive, root, result = map(Path, (archive, root, result))
wrong = root / "wrong-digest"
try:
    export_archive(archive, "0" * 64, wrong)
except ValueError:
    assert not wrong.exists()
else:
    raise RuntimeError("wrong digest accepted")
print("WRONG_DIGEST=REJECTED")
export_archive(archive, checksum, result)
try:
    export_archive(archive, checksum, result)
except FileExistsError:
    print("REUSE=REJECTED")
else:
    raise RuntimeError("existing export replaced")
'
"$test_py" -I -B -c "$export_check" "$pin/candidate" "$r6" "$r6_sum" "$pin" "$out/release" \
    2>&1 | tee "$out/export.log"
verify_archive "$out/release/$archive_name"
cmp "$r6" "$out/release/$archive_name"
cmp "$r6.sha256" "$out/release/$archive_name.sha256"
(cd "$out" && sha256sum *.log *.xml *.txt *.sha256 release/* >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
test "$(wc -l <"$out/SHA256SUMS")" = 14
sha256sum "$out/SHA256SUMS"
sync -f "$out"
~~~

После выключения проверьте образ и диск результатов. Откройте диск только для чтения. Сверьте SHA256SUMS из каталога задания, хеш и размер архива, хеш и точную строку sidecar. Скопируйте пару из release в новый локальный каталог, повторно сверьте хеши. Данные для следующего этапа берите только с диска результата этой VM. Сохраните оба XML для сравнения. Образ, архивы, XML и журналы оставьте локально.

## E. Отчёт Flash

Опубликуйте `docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, dashboard_py_sha256, panel_py_sha256 для tests/test_panel.py, pipeline_sha256, parent_pipeline_sha256, driver_sha256, parent_driver_sha256, exporter_sha256, delta_sha256, delta4_sha256, delta5_sha256 и names_sha256. Для src/xgw/watch/panel.py укажите watch_panel_sha256 и parent_watch_panel_sha256. Укажите repack_sha256, build_release_sha256, baseline_sha256, r6_archive_sha256, r6_sidecar_sha256, r6_archive_bytes, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256. При наличии прежних XML укажите prior_panel_state_sha256 и prior_x11_sha256. Для R2 укажите r2_sha256 `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` по прежнему отчёту.

Приведите строки ancestry.txt, SHA-256 образа до и после, окружения, каждого входа, sources.sha256, 14 выходов и SHA256SUMS. В списке выходов используйте относительные имена release/ для архива и sidecar. Для каждой фазы сообщите результат, RC, локальные поправки команд и первое отклонение. Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, REPACK, PREFIX, PANEL_IMPORT, OFFSCREEN, X11, FIRST_RETURN, PRIOR_PANEL_STATE, PRIOR_X11, CONTRACT, EXPORT, SHUTDOWN, TRANSFER, OVERALL. Укажите хеши пары в VM после сборки и проверок, на диске результата и после копирования. Укажите host_repack=false при отсутствии сборки на хосте. Сверьте две проверки отказа, 636 файлов в префиксе и список девяти модулей до и после.

В JSON укажите first_return для каждого из шести ключей в каждом режиме. Для возврата первой подписки покажите, что вторая остаётся выбранной до явного нажатия кнопки. Приведите числа обычных и мобильных строк, выбор и сохранение фильтра. Укажите 18 пар panel_switch, восемь пар hidden_inventory и hidden_transition и совпадение 38 старых ключей и их свойств с предыдущими XML при наличии. При отсутствии XML укажите NOT_AVAILABLE. Нужны 44 уникальных случая, 44 пары, четыре проверки импорта, 0 POST.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом.
