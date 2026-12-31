# ThinkCentre · P1 · Проверка выгрузки бандла для заданий R5

**Flash · задание `p1-subscription-r5-handoff-2026-12-31-5732051e` · 31 декабря 2026 года.**

[Отчёт по копии для возврата к R2](https://github.com/1521572-lang/xgw/blob/bab871aaf1417af77c34c9e191457ca048699471/docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.md) подтвердил 602 проверки. В блоке A предыдущего задания отсутствовала выгрузка code.bundle из Git. Flash восстановила команду и сверила SHA-256 до проверки Git. Проверьте новый помощник на текущем задании и трёх уже опубликованных заданиях R5. Он получает бандл из указанного коммита, сверяет контрольные суммы ТЗ и бандла, проверяет Git и сохраняет файл только при совпадении единственного ref и SHA кандидата. Сохраните исходные отчёты. Повторный запуск 602 проверок не требуется.

**Границы.** Только Flash. На ThinkCentre разрешены операции Git, проверка SHA и временные файлы для переноса в VM. Контракты выполните в одноразовой Ubuntu 24.04 amd64 без сети, обычным пользователем. Используйте отдельный XGW_ROOT. Рабочий шлюз, конфигурацию, подписки, БД и журналы не трогайте. Не запускайте CI, службы, наблюдение, строгий допуск, установку, откат, выпуск или слияние. Установка R5 требует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `5732051eb55abf13ee384f1b6a8ad763d9ce9c8e` |
| Родитель | `c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a` |
| Ref | `refs/heads/codex/subscription-r5-handoff-20261231` |
| SHA-256 бандла | `02a7ef837362ee72db785829e0ae6ef3eedf6301def0855a3164bb1dc06bfe4e` |
| candidate.tar | `55ce602c781c67856f365698748edea505cc4810b4f883972c0a2a8be36ae103` |
| parent.tar | `8aee450beb77189d0f9588f1eccd8c23b8d4daa3a9ee96fc457b497d0a6c8b79` |
| files | `dbb0b1510167fec4c4011f3262cc943c68233efe90dc8fc5a1e968bd34e1385f` |
| release_handoff_bundle.py | `644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613` |
| test_release_handoff_bundle.py | `3b26972caf9a99414b8389d5956725a67b1d11e0cda9cfab9c65c655845f71dc` |
| Отчёт копии | `bab871aaf1417af77c34c9e191457ca048699471` |
| MD | `bd6debac14dbd0a6443dd81996de7a741b2c2070ded5a368ad8d2419ef4a5058` |
| JSON | `21fb1cc01d5658e4c20991f712e1eb122f5e74cc6399201638b3123e6ce69380` |
| contracts.xml предыдущего задания | `9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R5 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| SHA-256 sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| Архив R4 для отрицательного контроля | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| sidebar.py · R2 | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` |
| sidebar.py · R4 | `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| sidebar.py · R5 | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=5732051eb55abf13ee384f1b6a8ad763d9ce9c8e
parent=c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r5-handoff-20261231
card=docs/handoff/P1-SUBSCRIPTION-R5-HANDOFF-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-r5-handoff.bundle
pin=$(mktemp -d /var/tmp/xgw-r5-handoff.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-r5-handoff-2026-12-31-5732051e' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-r5-handoff-2026-12-31-5732051e.{md,json})"
test "$(git rev-parse "$task^")" = bab871aaf1417af77c34c9e191457ca048699471
test "$(git rev-parse "$task^^")" = 4acff459e9e5e48bdb05dad09718d02f1cd66e20
test "$(git rev-parse "$task^^^")" = 1d71e3e6a21483c01136b27a0d57a9cc30204ec9
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx '02a7ef837362ee72db785829e0ae6ef3eedf6301def0855a3164bb1dc06bfe4e  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-r5-backup-20261230' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r5-backup-20261230')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "1d71e3e6a21483c01136b27a0d57a9cc30204ec9:docs/handoff/P1-SUBSCRIPTION-R5-BACKUP-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'e2af112a46a0c70484dff44ea513766a7b850b93bdc85054e9aafaabbd0fbc13  -'
git show "1d71e3e6a21483c01136b27a0d57a9cc30204ec9:docs/handoff/artifacts/xgw-p1-subscription-r5-backup.bundle" | sha256sum | grep -Fx 'e610552dba7a1c83d38ff2983199d48f431fa902ce6456c48fee713dbf80f6f4  -'
git show "bab871aaf1417af77c34c9e191457ca048699471:docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.md" | sha256sum | grep -Fx 'bd6debac14dbd0a6443dd81996de7a741b2c2070ded5a368ad8d2419ef4a5058  -'
git show "bab871aaf1417af77c34c9e191457ca048699471:docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.json" | sha256sum | grep -Fx '21fb1cc01d5658e4c20991f712e1eb122f5e74cc6399201638b3123e6ce69380  -'
git show "8dd3df0b1e142d5e6f6149ee5505e14da8d0c517:docs/handoff/P1-SUBSCRIPTION-R5-WINDOW-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '46a551bb3d919b0beffd006be6f95b15efe7ae4feb337edc828f53568557bb11  -'
git show "8dd3df0b1e142d5e6f6149ee5505e14da8d0c517:docs/handoff/artifacts/xgw-p1-subscription-r5-window.bundle" | sha256sum | grep -Fx '98591fdc77103c17d8133c05a7771fdddb344d5d3a3b8aa20f3da777b8e8c24e  -'
git show "5f5015952492b3197302eedbaf672ca4dc47ef5a:docs/reports/p1-subscription-r5-window-2026-12-30-9ba0abea.md" | sha256sum | grep -Fx '7d41d5eb097b9ecbdd0cbe8cdb0034c08658841a53fd0a4702e4bfa7fe8db579  -'
git show "5f5015952492b3197302eedbaf672ca4dc47ef5a:docs/reports/p1-subscription-r5-window-2026-12-30-9ba0abea.json" | sha256sum | grep -Fx '715513245a3d6c25eeb427ec2017e35a31782076988eed29ade5e059daeeb3a6  -'
git show "b3761657d3733bd9652a1c010da9df23c52cf469:docs/handoff/P1-SUBSCRIPTION-R5-PAIR-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '0830c9024d8e5c3d0041699d53d8a5f4ed8487104b27310ebfff5e84d0604dba  -'
git show "b3761657d3733bd9652a1c010da9df23c52cf469:docs/handoff/artifacts/xgw-p1-subscription-r5-pair.bundle" | sha256sum | grep -Fx 'bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579  -'
git show "be892f8545822825edf80e9cfa947cab8157519f:docs/reports/p1-subscription-r5-pair-2026-12-30-370418b0.md" | sha256sum | grep -Fx '06234464ff3b36141d50419947d01dd27659204f5d8c3c2f48bfbb1204698893  -'
git show "be892f8545822825edf80e9cfa947cab8157519f:docs/reports/p1-subscription-r5-pair-2026-12-30-370418b0.json" | sha256sum | grep -Fx '3f9856287c801f7ce2b0f2c29c699adcf181fc0c2ee188066fda81d01a2bc785  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:tests/test_release_handoff_bundle.py" | sha256sum | grep -Fx '3b26972caf9a99414b8389d5956725a67b1d11e0cda9cfab9c65c655845f71dc  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:docs/helpers/release_backup_window.py" | sha256sum | grep -Fx 'ba5558ee0d18c1f43d7dec65baa466c9c18c830af0b4921cdfaf94edf886aa5d  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:tests/test_release_backup_window.py" | sha256sum | grep -Fx '5ea8fef795bbfa52a5036193b3cc1567d88fc0eac30145557687ba9ba158277d  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:docs/helpers/release_archive_window_readiness.py" | sha256sum | grep -Fx '7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:tests/test_release_stable_health.py" | sha256sum | grep -Fx 'e1d82b965792e114ca9e25ea829a108d33911e3f3b363c5172f6b84fe85ee6ce  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:tests/test_release_window_archives.py" | sha256sum | grep -Fx '396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "d922e198b1f341eff357be49e0a46b0bc986be4d:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  -'
git show "5732051eb55abf13ee384f1b6a8ad763d9ce9c8e:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'

git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 02a7ef837362ee72db785829e0ae6ef3eedf6301def0855a3164bb1dc06bfe4e \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=02a7ef837362ee72db785829e0ae6ef3eedf6301def0855a3164bb1dc06bfe4e" "$pin/current.log"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t126')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t66')"

export_previous() {
    local label=$1 previous_task=$2 old_card=$3 old_cs=$4 old_bundle=$5 old_bs=$6
    local old_code=$7 old_ref=$8 old_parent=$9
    /usr/bin/python3 -I -B "$pin/export.py" --task "$previous_task" --card "$old_card" \
        --card-sha256 "$old_cs" --bundle "$old_bundle" --bundle-sha256 "$old_bs" \
        --candidate "$old_code" --ref "$old_ref" --output "$pin/$label.bundle" | tee "$pin/$label.log"
    grep -Fx "HANDOFF=PASS CANDIDATE=$old_code BUNDLE_SHA256=$old_bs" "$pin/$label.log"
    git show "$previous_task:$old_bundle" | cmp - "$pin/$label.bundle"
    test "$(git bundle list-heads "$pin/$label.bundle")" = "$old_code $old_ref"
    test "$(git show -s --format=%P "$old_code")" = "$old_parent"
}
export_previous backup 1d71e3e6a21483c01136b27a0d57a9cc30204ec9 docs/handoff/P1-SUBSCRIPTION-R5-BACKUP-THINKCENTRE-2026-12-30.md e2af112a46a0c70484dff44ea513766a7b850b93bdc85054e9aafaabbd0fbc13 \
    docs/handoff/artifacts/xgw-p1-subscription-r5-backup.bundle e610552dba7a1c83d38ff2983199d48f431fa902ce6456c48fee713dbf80f6f4 \
    c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a refs/heads/codex/subscription-r5-backup-20261230 9ba0abea33a1797769f4beb09840fb03ce104977
export_previous window 8dd3df0b1e142d5e6f6149ee5505e14da8d0c517 docs/handoff/P1-SUBSCRIPTION-R5-WINDOW-THINKCENTRE-2026-12-30.md 46a551bb3d919b0beffd006be6f95b15efe7ae4feb337edc828f53568557bb11 \
    docs/handoff/artifacts/xgw-p1-subscription-r5-window.bundle 98591fdc77103c17d8133c05a7771fdddb344d5d3a3b8aa20f3da777b8e8c24e \
    9ba0abea33a1797769f4beb09840fb03ce104977 refs/heads/codex/subscription-r5-window-20261230 370418b0ece3185c90b64be255482cd414a59511
export_previous pair b3761657d3733bd9652a1c010da9df23c52cf469 docs/handoff/P1-SUBSCRIPTION-R5-PAIR-THINKCENTRE-2026-12-30.md 0830c9024d8e5c3d0041699d53d8a5f4ed8487104b27310ebfff5e84d0604dba \
    docs/handoff/artifacts/xgw-p1-subscription-r5-pair.bundle bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579 \
    370418b0ece3185c90b64be255482cd414a59511 refs/heads/codex/subscription-r5-pair-20261230 63330a0b4baa4cc22de64bd60e3319e4f3c220f6
printf '%s\n' 'PREVIOUS_EXPORTS=PASS COUNT=3'
duplicate_rc=0
export_current >"$pin/duplicate.log" 2>&1 || duplicate_rc=$?
test "$duplicate_rc" = 2
grep -Fx 'HANDOFF=BLOCKED FileExistsError' "$pin/duplicate.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
printf '%s\n' 'DUPLICATE=REJECTED ORIGINAL=MATCH'

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_handoff_bundle.py\ntests/test_release_handoff_bundle.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$code" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_backup_window.py tests/test_release_backup_window.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
02a7ef837362ee72db785829e0ae6ef3eedf6301def0855a3164bb1dc06bfe4e  code.bundle
55ce602c781c67856f365698748edea505cc4810b4f883972c0a2a8be36ae103  candidate.tar
8aee450beb77189d0f9588f1eccd8c23b8d4daa3a9ee96fc457b497d0a6c8b79  parent.tar
dbb0b1510167fec4c4011f3262cc943c68233efe90dc8fc5a1e968bd34e1385f  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
PINS
~~~

Проверьте 24 источника, два изменённых файла стенда и 4 выгрузки. У родителя 125 и 65 коммитов от двух основ, у кандидата 126 и 66. Проверка прошлого задания ограничена получением бандла и сверкой его содержимого.

## B. Входы и подготовка VM

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar delta delta4 names input/
if [[ -n ${PRIOR_XML:-} ]]; then
    [[ "$PRIOR_XML" = /* && -f "$PRIOR_XML" && ! -L "$PRIOR_XML" ]]
    printf '%s  %s\n' 9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856 "$PRIOR_XML" | sha256sum --strict -c -
    install -m 0400 "$PRIOR_XML" input/prior.xml
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
~~~

Возьмите сохранённый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`. Используйте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. Четыре обязательных файла и при наличии prior.xml из `bab871aaf1417af77c34c9e191457ca048699471`. Сам sources.sha256 учитывается отдельно. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки.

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
pin=$(mktemp -d /var/tmp/xgw-r5-handoff.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-r5-handoff-2026-12-31-5732051e"
mkdir -m 700 "$out" "$pin"/{candidate,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 55ce602c781c67856f365698748edea505cc4810b4f883972c0a2a8be36ae103 "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
cd "$pin/candidate"
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
command -v git
git --version
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_handoff_bundle.py 2>&1 | tee "$pin/contracts.log"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
from collections import Counter
import hashlib, sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 12 and all(row["outcome"] == "passed" for row in cases.values())
assert all("test_release_handoff_bundle::" in key for key in cases)
names = Counter(key.split("::")[-1].split("[")[0] for key in cases)
assert names == {
    "test_export_reads_the_pinned_commit_even_when_checkout_differs": 1,
    "test_export_rejects_bad_binding_without_publishing": 8,
    "test_missing_bundle_stops_before_verification": 1,
    "test_invalid_bundle_with_matching_digest_is_not_exported": 1,
    "test_existing_export_is_never_overwritten": 1,
}
print("CONTRACTS=PASS TOTAL=12", dict(names))
prior = pin / "input/prior.xml"
if prior.is_file():
    assert hashlib.sha256(prior.read_bytes()).hexdigest() == "9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856"
    old = read(prior, Path.cwd())
    assert len(old) == 602 and all(row["outcome"] == "passed" for row in old.values())
    assert sum("test_release_backup_window::test_r5_backup_handoff_" in name for name in old) == 16
    assert sum("test_release_stable_health::test_r5_strict_window_with_three_members[" in name
               for name in old) == 10
    assert not old.keys() & cases.keys()
    print("PRIOR_XML=PASS PREVIOUS=602/602 BACKUP=16 WINDOW=10")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
PY
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
for name in environment.txt contracts.xml contracts.log contract-check.log; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
~~~

В VM проверьте только 12 новых случаев. Для них pytest создаёт локальные тестовые репозитории в TMPDIR без внешних адресов. Укажите версию Git. Сохраните причины отказов при неверном SHA, неправильном ref, отсутствии бандла, повреждённом формате и повторной записи. Если сохранён prior.xml, сопоставьте исходные ключи с результатом предыдущей приёмки. При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Сверьте неизменность образа после остановки.

## D. Отчёт Flash

Опубликуйте `docs/reports/p1-subscription-r5-handoff-2026-12-31-5732051e.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, exporter_sha256, export_tests_sha256, delta_sha256, delta4_sha256 и names_sha256. Укажите SHA коммита предыдущего отчёта копии в prior_report_sha и хеши MD и JSON в prior_report_md_sha256 и prior_report_json_sha256. При наличии prior.xml добавьте prior_contracts_report_sha и prior_contracts_xml_sha256. Для каждого из трёх прежних заданий перечислите SHA задания, кандидата, бандла и результат побайтной сверки. SHA-256 источников, образа, окружения, каждого входа, четырёх выходов и SHA256SUMS перенесите из проверенных списков. Приведите результат и RC каждой фазы. Нужны PIN, TARGET_HEADS, HANDOFF, PREVIOUS_EXPORTS, DUPLICATE, INPUTS, ENVIRONMENT, CONTRACTS, PRIOR_XML, SHUTDOWN и OVERALL. Укажите локальные поправки команд и первое отклонение. Отдельно отметьте, что проверки R5 по предыдущему отчёту приняты на стенде. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути, имена подписок или токены. Завершите работу отчётом.
