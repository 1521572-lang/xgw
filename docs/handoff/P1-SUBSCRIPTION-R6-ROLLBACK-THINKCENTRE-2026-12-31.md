# ThinkCentre · P1 · Обновление R2 до R6 и два способа возврата на стенде

**Flash · задание `p1-subscription-r6-rollback-2026-12-31-7edb9312` · 31 декабря 2026 года.**

[Передача R6 из VM](https://github.com/1521572-lang/xgw/blob/530c3f12c3231c290a79ac1d65f3bfdbffa5330a/docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md) подтвердила 44 пары сценариев и побайтное совпадение проверенного архива с локальной копией. Возьмите именно эту пару. Проверьте переход R2 → R6 и оба способа возврата в одноразовой VM по схеме [стенда R5](https://github.com/1521572-lang/xgw/blob/10711fc7f9d4addd2753e51e2b592b9693cc06f0/docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.md). На каждой фазе проверьте установленный модуль панели и поведение скрытой подписки. Ранее принятые проверки Qt из отчёта о передаче повторять не нужно. Для новых проверок используйте только синтетические данные.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в VM и обратно, управление VM. Выполняйте тесты в одноразовой Ubuntu 24.04 amd64 без внешней сети. Установка и возврат только внутри дочерней машины systemd-nspawn штатного стенда. Для команд с повышенными правами внутри гостя сначала используйте sudo -n. Не обращаться к рабочему шлюзу, его конфигурации, БД, журналам или службам. Не запускать внешний CI, не пересобирать архивы, не менять код, не выполнять слияние или выпуск. Установка на рабочий шлюз требует отдельного согласования.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `7edb9312eaac94a3d4db1d19305714eceef94e13` |
| Родитель | `12befc2e273f3b82f8948e229f126dfdbf68a2a8` |
| Ref | `refs/heads/codex/subscription-r6-rollback-20261231` |
| SHA-256 бандла | `5fc4c1d412c970528af5686af27823bb371ce1abf565661fdfcaa76b526de69a` |
| candidate.tar | `0a0eafc13559a0c809fa1951ff4426beab7f698974e7d9a5e987be5130372b24` |
| parent.tar | `5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0` |
| files | `d9dada4de36bcc0d87ea9595749b35fa7e72c7e85d880405b871f933736845ef` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| Sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| R6 · 2 233 108 байт | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| Sidecar R6 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| watch/panel.py · R2 и R5 | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` |
| watch/panel.py · R6 | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` |
| watch/status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| watch/status.py · R6 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| sidebar.py · R2 | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` |
| sidebar.py · R5 и R6 | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| release_subscription_probe.py | `e4ccfdd9dea461e0cf2983585df677e76f9352e544fb6fd6d546abbc37bc8a90` |
| release_web_rollback.py | `8c6fe2158b0a3ca751c64176e2b3c8d8f0f87994a4c763832eaf6a40ea5071bb` |
| test_machine.py | `ff2809e6dd43e8c37fbd42c95b76f42690c931bb28f1c0181229b317f05b2d45` |
| test_release_subscription_rollback.py | `05c7289662b2d3291546d6ba605832742115d85082545c723fea6f7289c2aeb3` |
| Отчёт о передаче R6 | `530c3f12c3231c290a79ac1d65f3bfdbffa5330a` |
| MD | `5e6bf9c8c44d04b10d7def634bc5284a82a91975fe8a1bfef99bb19995fd89fe` |
| JSON | `4ad8403a67e894f5953e9a37c0b0ad3d8ca81eadac5051028dbb2547315c7ddb` |
| Отчёт о возврате R5 | `10711fc7f9d4addd2753e51e2b592b9693cc06f0` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=7edb9312eaac94a3d4db1d19305714eceef94e13
parent=12befc2e273f3b82f8948e229f126dfdbf68a2a8
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r6-rollback-20261231
card=docs/handoff/P1-SUBSCRIPTION-R6-ROLLBACK-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-r6-rollback.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-r6-rollback.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "64192ac2ea8c403872dfead09a3b854fb23ca4f9" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-r6-rollback-2026-12-31-7edb9312' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-r6-rollback-2026-12-31-7edb9312.{md,json})"
test "$(git rev-parse "$task^")" = 530c3f12c3231c290a79ac1d65f3bfdbffa5330a
test "$(git rev-parse "$task^^")" = 956c8192477afafdc0ca1c5cd6d21b479002fa63
test "$(git rev-parse "$task^^^")" = fe1e1e72bee8b0c13628891ed0fefea42e396e24
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx '5fc4c1d412c970528af5686af27823bb371ce1abf565661fdfcaa76b526de69a  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-r6-transfer-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r6-transfer-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "fe1e1e72bee8b0c13628891ed0fefea42e396e24:docs/handoff/P1-SUBSCRIPTION-R6-TRANSFER-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx 'f8de3ee2298c83f333f2e270f0d27c6d17a5331ed91628a0d4fc8803ca4f17c8  -'
git show "fe1e1e72bee8b0c13628891ed0fefea42e396e24:docs/handoff/artifacts/xgw-p1-subscription-r6-transfer.bundle" | sha256sum | grep -Fx '76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b  -'
git show "530c3f12c3231c290a79ac1d65f3bfdbffa5330a:docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md" | sha256sum | grep -Fx '5e6bf9c8c44d04b10d7def634bc5284a82a91975fe8a1bfef99bb19995fd89fe  -'
git show "530c3f12c3231c290a79ac1d65f3bfdbffa5330a:docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.json" | sha256sum | grep -Fx '4ad8403a67e894f5953e9a37c0b0ad3d8ca81eadac5051028dbb2547315c7ddb  -'
git show "98ce023d9c8619ba5a1c5663b1420edaa14a2850:docs/handoff/P1-SUBSCRIPTION-R5-ROLLBACK-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '5f8d66587b98e16331222328db50cd95b8c9f3e69650ecb924fbb7f282931d63  -'
git show "98ce023d9c8619ba5a1c5663b1420edaa14a2850:docs/handoff/artifacts/xgw-p1-subscription-r5-rollback.bundle" | sha256sum | grep -Fx 'd18d87b3c7eacc314e3142a5ba04839348a62ee6acf49311658f3a34525fb609  -'
git show "10711fc7f9d4addd2753e51e2b592b9693cc06f0:docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.md" | sha256sum | grep -Fx '46dcd7ee0eeaff451f4dfee62bef7f463ce6f1f344612a60c66ae15650691075  -'
git show "10711fc7f9d4addd2753e51e2b592b9693cc06f0:docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.json" | sha256sum | grep -Fx '8e725405eb813bb9f7f70bc82fa4d8a556fda6b10e275e5bb0bfc289ed2bf43d  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/release_subscription_probe.py" | sha256sum | grep -Fx 'e4ccfdd9dea461e0cf2983585df677e76f9352e544fb6fd6d546abbc37bc8a90  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/release_web_rollback.py" | sha256sum | grep -Fx '8c6fe2158b0a3ca751c64176e2b3c8d8f0f87994a4c763832eaf6a40ea5071bb  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:tests/stand/test_machine.py" | sha256sum | grep -Fx 'ff2809e6dd43e8c37fbd42c95b76f42690c931bb28f1c0181229b317f05b2d45  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:tests/test_release_subscription_rollback.py" | sha256sum | grep -Fx '05c7289662b2d3291546d6ba605832742115d85082545c723fea6f7289c2aeb3  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/noble_stand_cleanup.py" | sha256sum | grep -Fx '07bd777ba97bc12a1ac781214efe2a7f797cd664686a357a86491ef933b26621  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/noble_vm_baseline.sh" | sha256sum | grep -Fx '434afb1230cb37cca2fab3cb6b4e7dab51653346c5e35f7bad0983d53e7f6c86  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:tests/test_gui_pool_replies.py" | sha256sum | grep -Fx 'f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/install_code_readiness.py" | sha256sum | grep -Fx '513b9879159c87a17cabf4db9de262b8abe57136979797863324b89923f05d2f  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/gui_dashboard_prefix.py" | sha256sum | grep -Fx 'baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:src/xgw/watch/panel.py" | sha256sum | grep -Fx '957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:src/xgw/watch/panel.py" | sha256sum | grep -Fx '2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 5fc4c1d412c970528af5686af27823bb371ce1abf565661fdfcaa76b526de69a \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=5fc4c1d412c970528af5686af27823bb371ce1abf565661fdfcaa76b526de69a" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t137')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t77')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row archive a403ef1c355bc9d479f0a18e4246342166754958 135 75
    count_row transfer "$parent" 136 76
    count_row rollback "$code" 137 77
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' f55a48126fc859cedfc490945e5386affbe5b9a1418d54035f042311ad0254f7 "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_subscription_probe.py\ndocs/helpers/release_web_rollback.py\ntests/stand/test_machine.py\ntests/test_release_subscription_rollback.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only 64192ac2ea8c403872dfead09a3b854fb23ca4f9 "$code" -- "${ship[@]}" >"$pin/delta5"
test "$(cat "$pin/delta5")" = src/xgw/watch/panel.py
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/panel.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py tests/test_vpn_ui_dashboard.py tests/test_panel.py tests/test_release_archive_gui.py docs/helpers/release_archive_gui.py tests/conftest.py tests/fixtures/gui/state-work.json docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
5fc4c1d412c970528af5686af27823bb371ce1abf565661fdfcaa76b526de69a  code.bundle
0a0eafc13559a0c809fa1951ff4426beab7f698974e7d9a5e987be5130372b24  candidate.tar
5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0  parent.tar
d9dada4de36bcc0d87ea9595749b35fa7e72c7e85d880405b871f933736845ef  files
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f  delta5
PINS
~~~

Сверьте 24 источника, текущее ТЗ и бандл. delta сравнивает R2 и R6, delta5 сравнивает R5 и R6. Для ancestry.txt сохраните три строки в порядке archive, transfer, rollback. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

## B. Входы для VM

Возьмите R2, контрольный R5 и архив R6 с sidecar из каталога release-copy по отчёту о передаче. Для R5 используйте его прежний sidecar. При отсутствии любого совпадающего входа зафиксируйте BLOCKED до загрузки VM. Входы проверяйте повторно после копирования. Подменять архивы или подставлять локальную сборку нельзя.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar delta5 delta names input/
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
copy_input "${XGW_R6_ARCHIVE:-}" upgrade.tar.gz 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
copy_input "${XGW_R6_SIDECAR:-}" upgrade.sha256 5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849
copy_input "${XGW_R5_ARCHIVE:-}" reference.tar.gz d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
copy_input "${XGW_R5_SIDECAR:-}" reference.sha256 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581
copy_input "${XGW_QT_CACHE:+$XGW_QT_CACHE/unit-qt-environment.txt}" unit-qt-environment.txt cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
copy_input "${XGW_XRAY_BIN:-}" xray e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d
copy_input "${XGW_SINGBOX_BIN:-}" sing-box 82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f
copy_input "${XGW_XRAY_BIN:+${XGW_XRAY_BIN%/*}/geoip.dat}" geoip.dat 283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4
copy_input "${XGW_XRAY_BIN:+${XGW_XRAY_BIN%/*}/geosite.dat}" geosite.dat daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7
test ! -e inputs.log
test "$(find input -type f | wc -l)" -eq 15
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
~~~

Передайте input в VM только для чтения. В sources.sha256 должны быть 15 строк. В отчёте укажите SHA-256 всех входов, образа, окружения, Xray, sing-box и обеих баз.

## C. Изолированная VM

Используйте одноразовый оверлей подготовленного образа Qt из R4, SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, запись `db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c`, основание `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`. Создайте новый instance-id. Используйте KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Задайте XGW_INPUT_DIR и XGW_RESULT_DIR. Предусмотрите время для запуска стенда и штатного выключения. Все блоки C–D выполняйте в одной сессии гостя. Используйте только локальную копию подготовленного в [стендовой проверке R3](https://github.com/1521572-lang/xgw/blob/0f44e7c6309ffb70f2e41d6353583dce3488a8f9/docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.md) окружение nspawn из сохранённого локального снимка или закреплённого офлайн-кеша. На одноразовом оверлее установлены 16 дополнительных пакетов. Сравните с исходным окружением Qt, затем проверьте точную сумму подготовленного окружения. Восстанавливайте его только из проверенных локальных входов до передачи кандидата. Подключать сеть для подготовки запрещено. Если нет совпадающего стенда, укажите ENVIRONMENT=BLOCKED. Не подключайте сеть.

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
work=$(mktemp -d /var/tmp/xgw-r6-rollback.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-r6-rollback-2026-12-31-7edb9312"
mkdir -m 700 "$out" "$work"/{candidate,baseline,xray,sing-box}
ip netns list >"$work/ns-before"
test ! -s "$work/ns-before"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 0a0eafc13559a0c809fa1951ff4426beab7f698974e7d9a5e987be5130372b24 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
printf '%s  %s\n' 5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0 "$XGW_INPUT_DIR/parent.tar" \
    e4ccfdd9dea461e0cf2983585df677e76f9352e544fb6fd6d546abbc37bc8a90 docs/helpers/release_subscription_probe.py \
    8c6fe2158b0a3ca751c64176e2b3c8d8f0f87994a4c763832eaf6a40ea5071bb docs/helpers/release_web_rollback.py \
    ff2809e6dd43e8c37fbd42c95b76f42690c931bb28f1c0181229b317f05b2d45 tests/stand/test_machine.py \
    05c7289662b2d3291546d6ba605832742115d85082545c723fea6f7289c2aeb3 tests/test_release_subscription_rollback.py \
    4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867 docs/helpers/release_archive_delta.py \
    07bd777ba97bc12a1ac781214efe2a7f797cd664686a357a86491ef933b26621 docs/helpers/noble_stand_cleanup.py \
    434afb1230cb37cca2fab3cb6b4e7dab51653346c5e35f7bad0983d53e7f6c86 docs/helpers/noble_vm_baseline.sh \
    f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd tests/test_gui_pool_replies.py \
    513b9879159c87a17cabf4db9de262b8abe57136979797863324b89923f05d2f docs/helpers/install_code_readiness.py \
    baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1 docs/helpers/gui_dashboard_prefix.py \
    d1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f docs/helpers/acceptance_test_gate.py \
    4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98 docs/helpers/noble_qt_environment.sh | sha256sum --strict -c -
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
test "$test_rc" = 0
~~~

Требуются TARGET 131/131. Включите 119 прежних случаев и 12 новых в test_release_subscription_rollback.py. Отдельно укажите две проверки пробы, проверку закреплённой пары и девять ожидаемых отказов при неверной привязке или подмене свидетельств. В C и D при отказе остановите зависимые этапы, сохраните доступные свидетельства и выполните очистку и выключение.

~~~bash
set -euo pipefail
RELEASE_SHA256=4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2233108
printf '%s  %s\n' 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e "$XGW_INPUT_DIR/baseline.tar.gz" | sha256sum --strict -c -
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' "$RELEASE_SHA256" | cmp - "$XGW_INPUT_DIR/upgrade.sha256"
mapfile -t delta <"$XGW_INPUT_DIR/delta"
test "${#delta[@]}" = 8
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$XGW_INPUT_DIR/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$XGW_INPUT_DIR/upgrade.tar.gz" --sha256 "$RELEASE_SHA256" \
    --source "$work/candidate" "${delta[@]}" | tee "$work/DELTA-R2-R6.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8' "$work/DELTA-R2-R6.log"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
reference_sha=d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
printf '%s  %s\n' "$reference_sha" "$XGW_INPUT_DIR/reference.tar.gz" | sha256sum --strict -c -
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' "$reference_sha" | cmp - "$XGW_INPUT_DIR/reference.sha256"
test "$(stat -c %s "$XGW_INPUT_DIR/reference.tar.gz")" = 2233002
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$XGW_INPUT_DIR/reference.tar.gz" --previous-sha256 "$reference_sha" \
    --archive "$XGW_INPUT_DIR/upgrade.tar.gz" --sha256 "$RELEASE_SHA256" \
    --source "$work/candidate" src/xgw/watch/panel.py | tee "$work/DELTA-R5-R6.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$work/DELTA-R5-R6.log"
for name in baseline reference upgrade; do
    case "$name" in
        baseline) sum=0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603 ;;
        reference) sum=a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd ;;
        upgrade) sum=a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd ;;
    esac
    tar -xOzf "$XGW_INPUT_DIR/$name.tar.gz" xgw/vpn_ui/xgw/sidebar.py | sha256sum | grep -Fx "$sum  -"
done
printf 'SIDEBARS=PASS R2 R5 R6\n' | tee "$work/SIDEBARS.log"
for name in baseline reference upgrade; do
    panel_hash=957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956
    status_hash=85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb
    if [[ $name == upgrade ]]; then panel_hash=2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d; fi
    if [[ $name == baseline ]]; then status_hash=3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68; fi
    tar -xOzf "$XGW_INPUT_DIR/$name.tar.gz" xgw/src/xgw/watch/panel.py | sha256sum | grep -Fx "$panel_hash  -"
    tar -xOzf "$XGW_INPUT_DIR/$name.tar.gz" xgw/src/xgw/watch/status.py | sha256sum | grep -Fx "$status_hash  -"
    printf '%s PANEL=%s STATUS=%s\n' "$name" "$panel_hash" "$status_hash" | tee -a "$work/PANELS.log"
done
test "$(cat "$XGW_INPUT_DIR/delta5")" = src/xgw/watch/panel.py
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
assert stamps["payload"] != "ab5114b533b5b968"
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

STAMPS должен получить `0ca812dfc4852181` у R2 и новый отпечаток R6, отличный от R3, R4 и R5. ARCHIVE_QT должен дать все 53 проверки из архива, без пропусков. Запишите фактический отпечаток R6.

## D. Обновление и возврат в systemd-nspawn

Используйте только штатный тест установки. Убедитесь, что исходная машина чистая, а каталог стенда отсутствует. При сбое сохраните журнал и выполните проверку очистки. В конце проверьте, что загрузка гостя не сменилась. В режиме проверки R2 и R6 поддерживают мобильную группу, выборочную маршрутизацию и фильтр свежих ответов. Для всех 16 фаз проверяются содержимое 636 файлов, активный комплект 1.0.9, метаданные панели, ответ HTTP, хеш status.py и состояние счётчиков. Дополнительно проверьте GUI_BACKEND, GUI_OVERVIEW и установленную логику выбора подписки в каждой фазе. При ошибке любой предварительной проверки пропустите SYSTEM.

~~~bash
set -euo pipefail
system_rc=BLOCKED
cleanup_rc=BLOCKED
audit_rc=BLOCKED
if [[ "$test_rc" = 0 && "$qt_rc" = 0 && "$stamp_rc" = 0 ]] &&
   [[ -x "$work/xray/xray" && -x "$work/sing-box/sing-box" ]] && command -v systemd-nspawn; then
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
machine_root="/var/lib/xgw-r6-rollback.${work##*.}"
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
    XGW_TEST_RELEASE_SUBSCRIPTION_HIDDEN=1 XGW_TEST_RELEASE_LOCAL_UNIT_ROLLBACK=1 XGW_TEST_RELEASE_GUI_SIDEBAR=1 \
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
    --subscription-panels 957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956 2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d \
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
printf 'TARGET=%s STAMPS=%s ARCHIVE_QT=%s SYSTEM=%s CLEANUP=%s AUDIT=%s\n' \
    "$test_rc" "$stamp_rc" "$qt_rc" "$system_rc" "$cleanup_rc" "$audit_rc" | tee "$work/rc.log"
for file in environment.txt PACKAGES.log TARGET.xml TARGET.log ARCHIVE_QT.xml ARCHIVE_QT.log STAMPS.log DELTA-R2-R6.log \
    DELTA-R5-R6.log SIDEBARS.log PANELS.log SYSTEM.xml SYSTEM.log AUDIT.log CLEANUP-BEFORE.json CLEANUP-AFTER.json rc.log; do
    if [[ -s "$work/$file" ]]; then
        install -m 0400 "$work/$file" "$out/$file"
    fi
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
if [[ "$system_rc" = 0 && "$cleanup_rc" = 0 && "$audit_rc" = 0 ]]; then
    test "$(wc -l <"$out/SHA256SUMS")" = 18
fi
sha256sum "$out/SHA256SUMS"
~~~

Требуются SYSTEM 1/1, 11 отклонённых неполных обновлений с сохранением R2, FRESH и UPGRADE с R6, PREVIOUS, RESTORE и LOCAL_RESTORE с R2. Укажите оба отпечатка, совпадение 10 юнитов, возврат локальных фрагментов после перезагрузки, целостность настроек, quick_check, состояние служб, проход через тестовый LAN и sing-box, удаление и восстановление состояния стенда. Для каждого этапа укажите SHA-256 status.py и RELEASE_STATUS_COUNTS. FRESH и UPGRADE должны дать MATCH. Для R2 фиксируйте фактическое наблюдение MATCH или STALE. Проверяйте 3/58 только в синтетическом сценарии предыдущего отчёта. У стенда свой состав. AUDIT должен дать PHASES=16, REJECTED=11, HTTP=96, FILE_HASHES=320, PANEL_STATE=16, ROUTE_POLICY=16, POOL_REPLIES=16, ARCHIVE_QT=53, MOBILE_GROUP=16, STATUS_COUNTS=16, SUBSCRIPTION_PICKER=16. Границу UTC учитывайте по фактическому счётчику NEXT_DAY. Укажите в порядке фаз все 16 строк RELEASE_SIDEBAR с полными хешами. В FRESH и UPGRADE ожидается R6, в остальных 14 фазах R2. Требуются SIDEBAR_BASE=14, SIDEBAR_UPGRADE=2, HIDDEN_SUBSCRIPTION=16, PANEL_BASE=14 и PANEL_UPGRADE=2. Для каждой фазы запишите полную строку RELEASE_PANEL_CODE и результат RELEASE_HIDDEN_SUBSCRIPTION. В FRESH и UPGRADE ожидаются SHA-256 R6 и FILTERED, в остальных фазах SHA-256 R2 и LEGACY. Проба подаёт неполный каталог с обычным именем A и мобильной меткой B для одного отпечатка и старый запасной B из ядра. При скрытии B на R6 видна только заблокированная запись A. На R2 остаются обе строки B. Проверяйте фактическое поведение из установленного модуля, включая оба возврата и все 11 отказов. В журнале каждой фазы отдельно проверьте отпечаток Qt. Сохраните оба способа отката и контроль 11 отказов.

Для FRESH и UPGRADE требуется NUMBERED. В основном списке каталог даёт 1/2 и 2/2. Во встроенном списке при фильтре ответивших B видна без серверов, после нового ответа появляется одна строка. В предыдущей версии ожидается LEGACY во всех остальных 14 фазах, включая отказы и оба способа возврата. Укажите последовательность всех 16 значений и результаты проверки идентификаторов A и B для синтетического состояния. Проба работает с синтетическими данными внутри машины, без сессии панели. Она проверяет установленные модули.

После любого исхода проверьте завершение стенда, отсутствие пространств имён, процессов, временных монтирований и каталогов. Выключите гостя штатно. Сохраните код возврата QEMU, признак выключения, отсутствие ошибок ввода-вывода и результат qemu-img check. Извлеките свидетельства из носителя результатов после остановки VM. Временный оверлей и приватные данные не публикуйте.

## E. Один отчёт Flash

Опубликуйте `docs/reports/p1-subscription-r6-rollback-2026-12-31-7edb9312.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, delta5_sha256, names_sha256, probe_sha256, audit_sha256, machine_sha256, tests_sha256. Укажите prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 для отчёта о передаче R6, r5_rollback_report_sha и его MD и JSON. Укажите SHA-256 r2_sha256, r5_archive_sha256, r5_sidecar_sha256, r6_archive_sha256, r6_sidecar_sha256, baseline_sidebar_sha256, upgrade_sidebar_sha256, baseline_panel_sha256, upgrade_panel_sha256, baseline_status_sha256 и upgrade_status_sha256. Укажите полную привязку 24 источников и три строки ancestry.txt, его хеш, входы, версии, образ и окружение до и после. Сверьте 15 строк sources.sha256. Для полного прохода нужны 18 выходов и SHA256SUMS.

Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, TARGET, DELTA_R2, DELTA_R5, SIDEBARS, PANELS, STAMPS, ARCHIVE_QT, SYSTEM, STATUS_COUNTS, SUBSCRIPTION_PICKER, HIDDEN_SUBSCRIPTION, AUDIT, CLEANUP, SHUTDOWN и OVERALL. Укажите RC, первое отклонение и локальные поправки команд по фазам. Приведите все 16 строк таблицы в порядке журнала с фазой, SHA-256 status.py, sidebar.py и panel.py, отпечатком Qt, значениями STATUS_COUNTS, SUBSCRIPTION_PICKER и HIDDEN_SUBSCRIPTION. Укажите 11 отказов, оба возврата, счётчики AUDIT, результаты проверки служб, базы, LAN, сохранения настроек и локальных фрагментов. При отсутствии обязательного входа или окружения укажите BLOCKED и сохраните доступные свидетельства.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом.
