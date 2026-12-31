# ThinkCentre · P1 · Проверка условий обновления R2 до R6 и копии для возврата в VM

**Flash · задание `p1-subscription-r6-window-2026-12-31-bbdcb44e` · 31 декабря 2026 года.**

[Стенд R6](https://github.com/1521572-lang/xgw/blob/db505d6da50d2c616f9917d3a39ffb6d2ef80465/docs/reports/p1-subscription-r6-rollback-2026-12-31-7edb9312.md) подтвердил два возврата к R2, 11 отказов и фильтрацию скрытой подписки. Код поставки совпадает с родительским. Проверьте строгий режим `--subscription-picker-r6` и передачу результата в `sample_after_r6_window` на временном дереве. Используйте [архив из VM](https://github.com/1521572-lang/xgw/blob/530c3f12c3231c290a79ac1d65f3bfdbffa5330a/docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md) и схему [проверки копии R5](https://github.com/1521572-lang/xgw/blob/bab871aaf1417af77c34c9e191457ca048699471/docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.md).

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в VM и обратно, управление VM. Все проверки выполняйте обычным пользователем в новой Ubuntu 24.04 amd64 без сети. Синтетические данные, временное дерево и подменённые часы. Не вызывайте наблюдение на рабочем шлюзе, не читайте его настройки, БД, журналы или службы. Не используйте sudo, не запускайте CI, сборку, установку, слияние или выпуск. Для работы с реальным шлюзом нужно отдельное решение владельца.

**Сверка предыдущего отчёта.** Зафиксируйте отдельным полем PRIOR_REVIEW, что в отчёте `db505d6da50d2c616f9917d3a39ffb6d2ef80465` подготовка стенда использовала сеть вопреки ТЗ, а тестовая VM работала офлайн. Для этой задачи используйте только готовый образ Qt. Уточните по Git две привязки из предыдущего отчёта. У `tests/test_subscription_pipeline.py` оба SHA-256 для `12befc2e273f3b82f8948e229f126dfdbf68a2a8` и `7edb9312eaac94a3d4db1d19305714eceef94e13` равны `60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751`. В JSON отчёта указан более ранний SHA-256 `4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965` из `a403ef1c`. У `src/xgw/watch/panel.py` совпадают кандидат стенда и его родитель, оба содержат R6. В архиве R5 используется `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956`. Укажите различие между родительским коммитом и контрольным архивом. Сверьте число 131 по девяти группам JSON, в строке суммы MD лишнее слагаемое 20. Не изменяйте прежнюю пару отчётов и не повторяйте стенд.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `bbdcb44eb1d9b9739c7afba3952cd729aea89d83` |
| Родитель | `7edb9312eaac94a3d4db1d19305714eceef94e13` |
| Ref | `refs/heads/codex/subscription-r6-window-20261231` |
| SHA-256 бандла | `7554efe21a9535d749574491a1a59f022acb0d96a68c9cc8b04d42b0fd04a0d1` |
| candidate.tar | `a312ad9bbff51f41650c99b5e32afbf1847d2dd07dc1759d7689c025bc5ac8b8` |
| parent.tar | `0a0eafc13559a0c809fa1951ff4426beab7f698974e7d9a5e987be5130372b24` |
| files | `265ba16b8ea8fca42df6f86b8fd3a8eab83840b08b89d149641c5f2b7419b37e` |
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
| release_archive_window_readiness.py | `4d12787a6df7bdbf610a2d94fe11db46f92c1735ca14e7049245f13da50592ff` |
| release_backup_window.py | `ca8ebefb23eb127bb32a61c1e139e041e03ac4e9269ceb7243f35483270ea9c9` |
| test_release_window_archives.py | `19caff37a9117e581fd133cc5433140c605db6353939280e2f58d93cb8cc07fe` |
| test_release_stable_health.py | `63f9135d66dc9f7a131c15d0bedca271214b44060fdf0525833f480f1ab7a0be` |
| test_release_backup_window.py | `d58c6b49b783903f5796c761eb57e21dca6cd85397ea28a7e77183aa3a851a12` |
| Отчёт стенда R6 | `db505d6da50d2c616f9917d3a39ffb6d2ef80465` |
| MD | `1a74a2d1b6c3e3fb172254fae6e7b92b3ebe96a23097a51ae7534d508c3ec9fb` |
| JSON | `a5d6e0caa8ec3aa61a4a6bcf12c12c24f93de864ed501fbebf3145e0d8cb8e3b` |
| Отчёт о передаче R6 | `530c3f12c3231c290a79ac1d65f3bfdbffa5330a` |
| Отчёт о копии R5 | `bab871aaf1417af77c34c9e191457ca048699471` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=bbdcb44eb1d9b9739c7afba3952cd729aea89d83
parent=7edb9312eaac94a3d4db1d19305714eceef94e13
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r6-window-20261231
card=docs/handoff/P1-SUBSCRIPTION-R6-WINDOW-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-r6-window.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-r6-window.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" 12befc2e273f3b82f8948e229f126dfdbf68a2a8 bab871aaf1417af77c34c9e191457ca048699471 "$code" "$parent" "$target" "64192ac2ea8c403872dfead09a3b854fb23ca4f9" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-r6-window-2026-12-31-bbdcb44e' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-r6-window-2026-12-31-bbdcb44e.{md,json})"
test "$(git rev-parse "$task^")" = db505d6da50d2c616f9917d3a39ffb6d2ef80465
test "$(git rev-parse "$task^^")" = e45e7f7fc068d4a76287dda100ab9f6fbdaf3e36
test "$(git rev-parse "$task^^^")" = 45a26bdb40160d940df9b35abac378af5fb7e46f
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx '7554efe21a9535d749574491a1a59f022acb0d96a68c9cc8b04d42b0fd04a0d1  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-r6-rollback-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r6-rollback-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "45a26bdb40160d940df9b35abac378af5fb7e46f:docs/handoff/P1-SUBSCRIPTION-R6-ROLLBACK-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '19340c513e7a972da83d981c69601c117d1e53e5f978b30f3b062a66af5e2be7  -'
git show "45a26bdb40160d940df9b35abac378af5fb7e46f:docs/handoff/artifacts/xgw-p1-subscription-r6-rollback.bundle" | sha256sum | grep -Fx '5fc4c1d412c970528af5686af27823bb371ce1abf565661fdfcaa76b526de69a  -'
git show "db505d6da50d2c616f9917d3a39ffb6d2ef80465:docs/reports/p1-subscription-r6-rollback-2026-12-31-7edb9312.md" | sha256sum | grep -Fx '1a74a2d1b6c3e3fb172254fae6e7b92b3ebe96a23097a51ae7534d508c3ec9fb  -'
git show "db505d6da50d2c616f9917d3a39ffb6d2ef80465:docs/reports/p1-subscription-r6-rollback-2026-12-31-7edb9312.json" | sha256sum | grep -Fx 'a5d6e0caa8ec3aa61a4a6bcf12c12c24f93de864ed501fbebf3145e0d8cb8e3b  -'
git show "530c3f12c3231c290a79ac1d65f3bfdbffa5330a:docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md" | sha256sum | grep -Fx '5e6bf9c8c44d04b10d7def634bc5284a82a91975fe8a1bfef99bb19995fd89fe  -'
git show "530c3f12c3231c290a79ac1d65f3bfdbffa5330a:docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.json" | sha256sum | grep -Fx '4ad8403a67e894f5953e9a37c0b0ad3d8ca81eadac5051028dbb2547315c7ddb  -'
git show "bab871aaf1417af77c34c9e191457ca048699471:docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.md" | sha256sum | grep -Fx 'bd6debac14dbd0a6443dd81996de7a741b2c2070ded5a368ad8d2419ef4a5058  -'
git show "bab871aaf1417af77c34c9e191457ca048699471:docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.json" | sha256sum | grep -Fx '21fb1cc01d5658e4c20991f712e1eb122f5e74cc6399201638b3123e6ce69380  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/release_archive_window_readiness.py" | sha256sum | grep -Fx '4d12787a6df7bdbf610a2d94fe11db46f92c1735ca14e7049245f13da50592ff  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/release_archive_window_readiness.py" | sha256sum | grep -Fx '7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/release_backup_window.py" | sha256sum | grep -Fx 'ca8ebefb23eb127bb32a61c1e139e041e03ac4e9269ceb7243f35483270ea9c9  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:docs/helpers/release_backup_window.py" | sha256sum | grep -Fx 'ba5558ee0d18c1f43d7dec65baa466c9c18c830af0b4921cdfaf94edf886aa5d  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:tests/test_release_backup_window.py" | sha256sum | grep -Fx 'd58c6b49b783903f5796c761eb57e21dca6cd85397ea28a7e77183aa3a851a12  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:tests/test_release_backup_window.py" | sha256sum | grep -Fx '5ea8fef795bbfa52a5036193b3cc1567d88fc0eac30145557687ba9ba158277d  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:tests/test_release_stable_health.py" | sha256sum | grep -Fx '63f9135d66dc9f7a131c15d0bedca271214b44060fdf0525833f480f1ab7a0be  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:tests/test_release_stable_health.py" | sha256sum | grep -Fx 'e1d82b965792e114ca9e25ea829a108d33911e3f3b363c5172f6b84fe85ee6ce  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:tests/test_release_window_archives.py" | sha256sum | grep -Fx '19caff37a9117e581fd133cc5433140c605db6353939280e2f58d93cb8cc07fe  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:tests/test_release_window_archives.py" | sha256sum | grep -Fx '396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/release_native_audit.py" | sha256sum | grep -Fx 'c65256802db856bfeecdeade9d57efd761ed0eb37d5d0ea4acbca1b4a9507791  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/install_code_runtime.py" | sha256sum | grep -Fx 'c0f7b455a647ddaf3cbc3c7fe9d8f2552ef92764ee94a898d35dbbe41fd9bef2  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/install_code_readiness.py" | sha256sum | grep -Fx '513b9879159c87a17cabf4db9de262b8abe57136979797863324b89923f05d2f  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:src/xgw/watch/panel.py" | sha256sum | grep -Fx '2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:src/xgw/watch/status.py" | sha256sum | grep -Fx '85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git show "bbdcb44eb1d9b9739c7afba3952cd729aea89d83:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751  -'
git show "7edb9312eaac94a3d4db1d19305714eceef94e13:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751  -'
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 7554efe21a9535d749574491a1a59f022acb0d96a68c9cc8b04d42b0fd04a0d1 \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=7554efe21a9535d749574491a1a59f022acb0d96a68c9cc8b04d42b0fd04a0d1" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t138')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t78')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row transfer 12befc2e273f3b82f8948e229f126dfdbf68a2a8 136 76
    count_row rollback "$parent" 137 77
    count_row window "$code" 138 78
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' 1998cc84bb34240a40841c31caa23c1672dc01ef0408671e028cbf5b2f1f9fa0 "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_archive_window_readiness.py\ndocs/helpers/release_backup_window.py\ntests/test_release_backup_window.py\ntests/test_release_stable_health.py\ntests/test_release_window_archives.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only 64192ac2ea8c403872dfead09a3b854fb23ca4f9 "$code" -- "${ship[@]}" >"$pin/delta5"
test "$(cat "$pin/delta5")" = src/xgw/watch/panel.py
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/panel.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --exit-code "$parent" "$code" -- docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py tests/test_vpn_ui_dashboard.py tests/test_panel.py tests/test_release_archive_gui.py docs/helpers/release_archive_gui.py tests/conftest.py tests/fixtures/gui/state-work.json docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- tests/test_subscription_pipeline.py docs/helpers/release_native_audit.py docs/helpers/release_archive_delta.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
7554efe21a9535d749574491a1a59f022acb0d96a68c9cc8b04d42b0fd04a0d1  code.bundle
a312ad9bbff51f41650c99b5e32afbf1847d2dd07dc1759d7689c025bc5ac8b8  candidate.tar
0a0eafc13559a0c809fa1951ff4426beab7f698974e7d9a5e987be5130372b24  parent.tar
265ba16b8ea8fca42df6f86b8fd3a8eab83840b08b89d149641c5f2b7419b37e  files
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f  delta5
PINS
~~~

Сверьте 30 источников, текущее ТЗ и бандл. delta сравнивает R2 и R6, delta5 сравнивает R5 и R6. Для ancestry.txt сохраните три строки в порядке transfer, rollback, window. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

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
copy_input "${XGW_R6_ARCHIVE:-}" candidate.tar.gz 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
copy_input "${XGW_R6_SIDECAR:-}" candidate.sha256 5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849
copy_input "${XGW_R5_ARCHIVE:-}" reference.tar.gz d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
copy_input "${XGW_R5_SIDECAR:-}" reference.sha256 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml 9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856
fi
test ! -e inputs.log
expected=10
if [[ -n ${PRIOR_XML:-} ]]; then expected=11; fi
test "$(find input -type f | wc -l)" -eq "$expected"
(cd input && LC_ALL=C sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
(cd input && awk 'NF != 2 {exit 1} {print $2, $1}' sources.sha256)
~~~

Входы передайте на носителе только для чтения. При наличии PRIOR_XML используйте только contracts.xml из отчёта `bab871aaf1417af77c34c9e191457ca048699471` (602 случая), иначе укажите PRIOR_XML=NOT_AVAILABLE. Файл sources.sha256 содержит 10 строк без XML или 11 с XML. При недостающем обязательном входе оформите BLOCKED.

Используйте исходный готовый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов, отдельный диск для результатов. Сеть запрещена во всех фазах, включая подготовку. Не устанавливайте пакеты. Если образ или окружение отсутствуют, зафиксируйте ENVIRONMENT=BLOCKED. После штатного выключения проверьте код QEMU, qemu-img check, неизменность образа и совпадение перенесённых выходов с диском результатов.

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
pin=$(mktemp -d /var/tmp/xgw-r6-window.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-r6-window-2026-12-31-bbdcb44e"
mkdir -m 700 "$out" "$pin"/{candidate,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' a312ad9bbff51f41650c99b5e32afbf1847d2dd07dc1759d7689c025bc5ac8b8 "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
cd "$pin/candidate"
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_health_watch.py \
    tests/test_release_stable_health.py tests/test_release_measured_health.py \
    tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    tests/test_rotation_journal.py tests/test_release_window_archives.py tests/test_release_backup_window.py \
    tests/test_rotation.py tests/test_daemon.py::test_no_plan_context_planner_delay_by_state \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then

    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 661 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 214, "test_release_stable_health": 112,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 102, "test_release_backup_window": 56,
    "test_rotation": 21, "test_daemon": 4,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 21 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if
         "test_release_window_archives::test_subscription_picker_requires_exact_r2_to_r4_transition" in name}
assert len(added) == 18
assert sum("test_mobile_status_requires_exact_r2_to_r3_transition" in name for name in cases) == 11
print("SUBSCRIPTION_PICKER_R4=PASS", len(added))
r5 = {name for name in cases if
      "test_release_window_archives::test_subscription_picker_requires_exact_r2_to_r5_transition[" in name}
assert len(r5) == 24
assert {name.rsplit("[", 1)[-1][:-1] for name in r5} == {
    "none", "wrong_base", "wrong_candidate", "non_strict", "mixed_modes", "wrong_path",
    "status_only", "extra_change", "wrong_layout", "renamed", "incomplete_install",
    "wrong_units", "bundle", "mixed_install", "code_only", "incorrect_overlap",
    "wrong_delta", "prior_block", "r4_for_r5", "r5_for_r4", "both_pickers",
    "base_sidebar", "r4_sidebar", "foreign_sidebar",
}
print("SUBSCRIPTION_PICKER_R5=PASS", sorted(r5))
window = {name for name in cases if
          "test_release_stable_health::test_r5_strict_window_with_three_members[" in name}
assert len(window) == 10
assert {name.rsplit("[", 1)[-1].split("-", 1)[0] for name in window} == {
    "healthy", "checking", "new_member", "unavailable", "unmeasured",
    "assembly", "daemon", "mixed_files", "missing_unit", "bundle",
}
print("WINDOW_R5=PASS", sorted(window))
handoff = {name for name in cases if
           "test_release_backup_window::test_r5_backup_handoff_" in name}
assert len(handoff) == 16
expected = {
    "reordered": {"3"},
    "rejects_gate": {"wrong_pair", "blocked", "unstable", "short", "stale",
                     "unmeasured", "empty", "missing", "incomplete"},
    "rejects_drift": {"count", "replacement", "build", "settings", "daemon", "gap"},
}
for group, expected_ids in expected.items():
    selected = [name for name in handoff if f"test_r5_backup_handoff_{group}[" in name]
    assert len(selected) == len(expected_ids)
    for name in selected:
        params = name.rsplit("[", 1)[-1][:-1].split("-")
        assert "3" in params and sum(item in expected_ids for item in params) == 1
    assert {item for name in selected for item in name.rsplit("[", 1)[-1][:-1].split("-")
            if item in expected_ids} == expected_ids
print("BACKUP_HANDOFF_R5=PASS", sorted(handoff))
r6 = {name for name in cases if "test_subscription_picker_requires_exact_r2_to_r6_transition[" in name}
window6 = {name for name in cases if "test_r6_strict_window_with_three_members[" in name}
handoff6 = {name for name in cases if "test_r6_backup_handoff_" in name}
assert (len(r6), len(window6), len(handoff6)) == (27, 10, 22)
def ids(names):
    return {name.rsplit("[", 1)[-1][:-1] for name in names}
assert ids(r6) == (ids(r5) - {"r4_for_r5", "r5_for_r4"}) | {
    "r5_for_r6", "r6_for_r5", "base_panel", "foreign_panel", "foreign_status",
}
assert ids(window6) == ids(window)
layout = {name for name in handoff6 if "test_r6_backup_handoff_rejects_layout[" in name}
assert ids(layout) == {"wrong_base", "r6_for_r5", "missing_layout", "overlap", "units", "bundle"}
assert {name.replace("test_r5_", "test_r6_").replace("R5_BACKUP_", "R6_BACKUP_")
        for name in handoff} == handoff6 - layout
new = r6 | window6 | handoff6
assert len(new) == 59
print("SUBSCRIPTION_PICKER_R6=PASS", sorted(r6))
print("WINDOW_R6=PASS", sorted(window6))
print("BACKUP_HANDOFF_R6=PASS", sorted(handoff6))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 602 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - new
    print("PRIOR_XML=PASS PREVIOUS=602/602")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
test "$contract_rc" = 0
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~
Ожидаются 661 уникальный случай в десяти модулях. Сохраните все 602 прежних ключа. Для 27 новых проверок архивов укажите отдельно отклонение неверной пары до наблюдения, ошибку состава файлов и блокировку после проверки установки. Сверьте 10 сценариев окна с тремя участниками и 58 запасными. Ожидается успех на 300 с в healthy, на 310 с в checking, на 460 с после сброса в unmeasured и assembly. Проверьте блокировки new_member, unavailable, daemon, mixed_files, missing_unit и bundle.

Для 22 проверок копии укажите один успешный случай перестановки, 15 отказов до чтения снимка и 6 отказов на границе копирования. Среди отказов до чтения проверьте подмены R5/R6 в обе стороны, неверную базу, отсутствие манифеста установки, 629 вместо 628 совпадений, девять юнитов и отсутствие комплекта. Приведите точные коды отказов. При неполном наборе или несовпадении ключей зафиксируйте первое отклонение. Сохраните доступные свидетельства.

## D. Сверка архивов и проверка копии на временном дереве

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$pin/input/candidate.tar.gz")" = 2233108
test "$(stat -c %s "$pin/input/reference.tar.gz")" = 2233002
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 | cmp - "$pin/input/candidate.sha256"
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 | cmp - "$pin/input/reference.sha256"
mapfile -t delta <"$pin/input/delta"
test "${#delta[@]}" = 8
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$pin/input/candidate.tar.gz" --sha256 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 \
    --source "$pin/candidate" "${delta[@]}" | tee "$pin/DELTA-R2-R6.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8' "$pin/DELTA-R2-R6.log"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/reference.tar.gz" --previous-sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --archive "$pin/input/candidate.tar.gz" --sha256 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 \
    --source "$pin/candidate" src/xgw/watch/panel.py | tee "$pin/DELTA-R5-R6.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R5-R6.log"
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src \
    TMPDIR="$pin/contract-tmp" /usr/bin/python3 -B -P - "$pin/input" <<'PY' | tee "$pin/pair.log"
import json, shutil, sys
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from docs.helpers import release_archive_window_readiness as check
from docs.helpers import release_backup_window as backup
from docs.helpers.release_native_audit import MOBILE_REHEARSAL
from xgw import zapret2_bundle
from xgw.install import DESKTOP_ENTRY
from xgw.paths import Paths

source = Path(sys.argv[1])
assert MOBILE_REHEARSAL == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert check.SUBSCRIPTION_PICKER_R6_SHA256 == "4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48"
assert check.SUBSCRIPTION_PICKER_R5_SHA256 == "d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634"
with TemporaryDirectory() as work:
    trees = {}
    for name, digest in (("baseline", MOBILE_REHEARSAL), ("reference", check.SUBSCRIPTION_PICKER_R5_SHA256),
                         ("candidate", check.SUBSCRIPTION_PICKER_R6_SHA256)):
        folder = Path(work) / name
        folder.mkdir()
        check.prepare_archive(source / (name + ".tar.gz"), digest, folder)
        trees[name] = folder / "xgw"
    old, r5, r6 = [trees[name] for name in ("baseline", "reference", "candidate")]
    changes = check.R6_CHANGES
    assert len(changes) == 8
    check.check_archive_changes(old, r5, check.SUBSCRIPTION_PICKER_CHANGES,
                                 "subscription", sidebars=check.R5_SIDEBARS)
    check.check_archive_changes(old, r6, changes, "subscription")
    check.check_archive_changes(r5, r6, {check.PANEL}, "subscription")
    for tree, panel, status, sidebar in (
        (old, "957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956", "3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68", "0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603"),
        (r5, "957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956", "85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb", "a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd"),
        (r6, "2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d", "85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb", "a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd"),
    ):
        manifest = check.files.manifest(tree)
        assert len(manifest) == 636
        assert (manifest[check.PANEL], manifest[check.STATUS], manifest[check.SIDEBAR]) == (panel, status, sidebar)
    for tree, expected, label in ((r5, changes, "R5_AS_R6"), (r6, check.SUBSCRIPTION_PICKER_CHANGES, "R6_AS_R5")):
        try:
            check.check_archive_changes(old, tree, expected, "subscription", sidebars=check.R5_SIDEBARS)
        except ValueError as exc:
            assert str(exc) == "unexpected subscription change"
        else:
            raise AssertionError(label)
        print(label + "=REJECTED")
    print("PAIR_LAYOUT=PASS FILES=636 UNCHANGED=628 CHANGED=8 R5_TO_R6=1")
    root = Path(work) / "fixture"
    root.mkdir()
    for source_dir, target_dir in check.files.LAYOUT:
        shutil.copytree(old / source_dir, root / target_dir)
    shutil.copyfile(old / "config.example.toml", root / check.files.EXAMPLE)
    before = check.files.readiness(old, r6, root)
    assert before["state"] == "BASELINE" and before["expected"] == before["matched_baseline"] == 636
    assert before["matched_candidate"] == 628 and before["changed"] == 8
    assert not any(before[key] for key in ("missing", "extra", "drift"))
    target = root / check.PANEL
    shutil.copyfile(r6 / "src/xgw/watch/panel.py", target)
    mixed = check.files.readiness(old, r6, root)
    assert mixed["state"] == "MIXED" and mixed["matched_baseline"] == 635
    assert mixed["matched_candidate"] == 629 and mixed["changed"] == 8
    shutil.copyfile(old / "src/xgw/watch/panel.py", target)
    assert check.files.readiness(old, r6, root) == before
    print("STAGED_LAYOUT=PASS BASELINE=636 MIXED=635 RESTORED=636")
    # Use only the temporary R2 tree. Simulate the daemon and the clock.
    paths = Paths(root)
    paths.systemd_dir.mkdir(parents=True)
    for name in check.UNIT_FILES:
        shutil.copyfile(old / "packaging" / name, paths.systemd_dir / name)
    shutil.copytree(old / zapret2_bundle.RELATIVE, paths.opt / zapret2_bundle.RELATIVE)
    paths.launcher.parent.mkdir(parents=True)
    paths.launcher.write_text(check.LAUNCHER.format(lib=paths.lib_dir.as_posix()))
    paths.launcher.chmod(0o700)
    paths.desktop_file.parent.mkdir(parents=True)
    paths.desktop_file.write_text(DESKTOP_ENTRY.format(
        launcher=paths.launcher.as_posix(), icon="xgw", url="http://127.0.0.1:8080/"))
    runtime = check.runtime
    paths.etc.mkdir(parents=True, exist_ok=True)
    (paths.etc / "config.toml").write_text("[xray]\nhttp_port = 10809\n")
    (paths.etc / "panel.json").write_text("{}")
    (root / runtime.BASE_CONFIG).parent.mkdir(parents=True)
    (root / runtime.BASE_CONFIG).write_text("{}")
    paths.run.mkdir(parents=True)
    clock = SimpleNamespace(t=0)
    clock.time = lambda: 2000 + clock.t
    clock.monotonic = lambda: 500 + clock.t
    identity = check.DaemonIdentity("fixture", 123, 1000)
    check.time = backup.time = clock
    check.daemon_identity = lambda: identity
    def unit_properties(name, keys):
        assert keys == check.SYSTEMD_PROPERTIES
        fragment = check.SYSTEMD_FRAGMENTS[name]
        return {"LoadState": "loaded", "FragmentPath": str(Path("/") / check.files.SYSTEMD / fragment),
                "DropInPaths": "", "NeedDaemonReload": "no"}
    check._unit_properties = unit_properties
    def unit_state(name):
        if name in ("xgw.service", "xgw-xray.service", runtime.SERVICE["legacy"]):
            return "loaded", "active", 123
        assert name in runtime.SERVICE.values()
        return "loaded", "inactive", 0
    runtime.unit_state = unit_state
    row = {
        "since": 1500, "daemon": True, "state": "HEALTHY", "pending_restart": False,
        "capture": {"mode": "on", "lifecycle": "connected"}, "xray": {"ok": True},
        "singbox": {"generations": {"active": "legacy"}},
        "members": [{"fingerprint": f"fixture-{i}", "alive": True} for i in range(3)],
        "spares": [{} for _ in range(58)], "assembly": {"state": "idle", "builds": 10},
        "watchdog": {"phase": "complete", "tick_failed_at": None},
    }
    def advance(seconds):
        assert seconds in (0, 10) and clock.t <= 300
        clock.t += seconds
        row["updated"] = clock.time()
        row["watchdog"]["health_observed"] = clock.monotonic()
        paths.status_file.write_text(json.dumps(row))
    clock.sleep = advance
    advance(0)
    opening = {"invocation": identity.invocation, "since": row["since"],
               "members": sorted(map(list, check._member_keys(row["members"]))),
               "slot": "legacy", "port": 10809, "settings": runtime.settings(root)}
    gate = check.assess(old, r6, root, inspect_systemd=True, recheck_systemd=True,
                        inspect_unit_directives=True, inspect_desktop_entrypoints=True,
                        desktop_data_dirs=(Path("/usr/local/share"),), require_measured_health=True,
                        require_stable_health=True, strict_window=True, wait_for_idle=True,
                        wait_for_members=True)
    check.check_mobile_installation(gate, subscription_picker_r6=True)
    gate["archives"] = {"baseline_sha256": MOBILE_REHEARSAL,
                        "upgrade_sha256": check.SUBSCRIPTION_PICKER_R6_SHA256}
    assert gate["window_check"]["state"] == "CHECKS_PASSED" and not gate["blocked_by"]
    assert gate["health_window"]["completed"] == 31 and clock.t == 300
    assert gate["health_window"]["observed_s"] == gate["health_window"]["measurement_span_s"] == 300
    assert gate["snapshot"]["members"] == {"alive": 3, "dead": 0, "unmeasured": 0}
    assert gate["snapshot"]["spares"]["total"] == 58
    assert gate["installed"] == before and gate["registered_units"]["matched"] == 10
    assert gate["release_bundle"]["target"] == "MATCH" and gate["systemd"]["confirmed"] == 5
    assert gate["desktop_entrypoints"] == {"launcher": "MATCH", "desktop_file": "MATCH"}
    assert gate["session_desktop_entrypoint"] == {"state": "MATCH", "source": "system"}
    assert gate["systemd_recheck"]["state"] == "STABLE"
    assert "fixture-" not in json.dumps(gate)
    print("SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10")
    gate = json.loads(json.dumps(gate))
    anchor = backup.sample_after_r6_window(root, opening, gate)
    for name, sampler, upgrade, error in (
        ("BACKUP_R5_AS_R6", backup.sample_after_r6_window, check.SUBSCRIPTION_PICKER_R5_SHA256, "R6"),
        ("BACKUP_R6_AS_R5", backup.sample_after_r5_window, check.SUBSCRIPTION_PICKER_R6_SHA256, "R5"),
    ):
        test_gate = {**gate, "archives": {**gate["archives"], "upgrade_sha256": upgrade}}
        try:
            sampler(root, opening, test_gate)
        except runtime.StateError as exc:
            assert str(exc) == error + "_BACKUP_ARCHIVE_MISMATCH"
        else:
            raise AssertionError(name)
        print(name + "=REJECTED")
    copy = Path(work) / "copy"
    shutil.copytree(root, copy)
    assert check.files.readiness(old, r6, copy) == before
    assert check.files.registered_units(r6, copy, list(check.UNIT_FILES))["matched"] == 10
    assert check.files.release_bundle_status(r6, copy)["target"] == "MATCH"
    assert runtime.settings(copy) == opening["settings"]
    row["members"].reverse()
    advance(10)
    end = backup.sample_after_r6_window(root, opening, gate, previous=anchor)
    assert end["builds"] == anchor["builds"] == 10 and end["settings"] == anchor["settings"]
    print("COPY_BOUNDARIES=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH")
    row["members"][0]["fingerprint"] = "fixture-other"
    paths.status_file.write_text(json.dumps(row))
    try:
        backup.sample_after_r6_window(root, opening, gate, previous=anchor)
    except runtime.StateError as exc:
        assert str(exc) == "XGW_MEMBERS_CHANGED"
    else:
        raise AssertionError("changed roster accepted")
    print("SAME_COUNT_REPLACEMENT=REJECTED REASON=XGW_MEMBERS_CHANGED")

PY
grep -Fx 'PAIR_LAYOUT=PASS FILES=636 UNCHANGED=628 CHANGED=8 R5_TO_R6=1' "$pin/pair.log"
grep -Fx R5_AS_R6=REJECTED "$pin/pair.log"
grep -Fx R6_AS_R5=REJECTED "$pin/pair.log"
grep -Fx BACKUP_R5_AS_R6=REJECTED "$pin/pair.log"
grep -Fx BACKUP_R6_AS_R5=REJECTED "$pin/pair.log"
grep -Fx 'STAGED_LAYOUT=PASS BASELINE=636 MIXED=635 RESTORED=636' "$pin/pair.log"
grep -Fx 'SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10' "$pin/pair.log"
grep -Fx 'COPY_BOUNDARIES=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH' "$pin/pair.log"
grep -Fx 'SAME_COUNT_REPLACEMENT=REJECTED REASON=XGW_MEMBERS_CHANGED' "$pin/pair.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
for name in environment.txt contracts.xml contracts.log contract-check.log DELTA-R2-R6.log DELTA-R5-R6.log pair.log; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
(cd "$out" && awk 'NF != 2 {exit 1} {print $2, $1}' SHA256SUMS)
~~~

При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Сверьте неизменность образа после остановки. Подтвердите проверку семи выходов по SHA256SUMS. Временная копия проверяется только на стенде. Указанные 31 чтение относятся к синтетическому окну, а два чтения по краям копии выполняются отдельно.

## E. Отчёт Flash

Опубликуйте `docs/reports/p1-subscription-r6-window-2026-12-31-bbdcb44e.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, helper_sha256, backup_helper_sha256, window_tests_sha256, tests_sha256, backup_tests_sha256, delta_sha256, delta5_sha256 и names_sha256. Поля helper_sha256, backup_helper_sha256, window_tests_sha256, tests_sha256, backup_tests_sha256 относятся к пяти файлам в таблице в том же порядке. В prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 укажите отчёт стенда R6. Для prior.xml при наличии укажите prior_contracts_report_sha и prior_contracts_xml_sha256.

Укажите полные SHA-256 трёх архивов, двух sidecar, panel.py, status.py, sidebar.py для трёх версий, входов, образа, окружения и семи выходов. Для JSON перенесите значения из проверенных списков входов и выходов. Укажите SHA-256 sources.sha256, ancestry.txt и SHA256SUMS. Сверьте каждый итог с RC, приведите первое отклонение и локальные поправки команд. Подтвердите отсутствие сети при подготовке и проверке.

Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, PRIOR_REVIEW, INPUTS, ENVIRONMENT, CONTRACTS, PRIOR_XML, SUBSCRIPTION_PICKER_R6, WINDOW_R6, BACKUP_HANDOFF_R6, DELTA_R2, DELTA_R5, PAIR_LAYOUT, R5_AS_R6, R6_AS_R5, BACKUP_R5_AS_R6, BACKUP_R6_AS_R5, STAGED_LAYOUT, SYNTHETIC_WINDOW, COPY_BOUNDARIES, SAME_COUNT_REPLACEMENT, SHUTDOWN и OVERALL. Для двух проверок подмены на каждом этапе ожидается REJECTED. Для временного дерева укажите 636/635/636 и 628/629/628, 10 юнитов, совпадение комплекта и настроек. При отсутствии обязательного входа или окружения укажите BLOCKED и сохраните доступные свидетельства. Нужен один отчёт при любом исходе.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом.
