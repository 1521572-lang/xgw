# ThinkCentre · P2 · Повторный выбор подписки после обновления открытого списка Qt

**Flash · задание `p2-subscription-r5-popup-retry-2026-12-31-dcdaabed` · 31 декабря 2026 года.**

[Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/036f9cd496d48dbbd1b8eb9b600fe91b08763cb2/docs/reports/p2-subscription-r5-popup-2026-12-31-195e5704.md) подтвердил восемь сценариев открытого списка в VM. Таблица сигналов была составлена по отдельному запуску на хосте. Теперь тест записывает состояние Qt в XML внутри VM. Проверьте, что при отмене можно снова открыть список и выбрать нужную подписку одним действием. Данные о выборе берите из XML этого прогона.

**Границы.** Только Flash. На ThinkCentre разрешены операции Git, сверка SHA и временные файлы для переноса в VM. Запуск Qt, сбор сигналов, диагностику и сверку XML выполняйте только в одноразовой Ubuntu 24.04 amd64 без сети, обычным пользователем. Для каждого архива используйте отдельное временное дерево. Рабочий шлюз, конфигурацию, подписки, БД и журналы не трогайте. Не запускайте CI, службы, наблюдение, строгий допуск, установку на шлюз, откат, выпуск или слияние. Установка R5 требует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `dcdaabedfb40fcbdb655c62d82115b24345db772` |
| Родитель | `195e57042d0b0854621b6ef70abe3a60ce831642` |
| Ref | `refs/heads/codex/subscription-r5-popup-retry-20261231` |
| SHA-256 бандла | `3cd6606dd2058954e8dc29abcef777a1638f6ee71fc2bc80a8d908fcc3278133` |
| candidate.tar | `9b76dfea242455803e59cf8457bb84711b88040901d5c114240bc7c791d291b8` |
| parent.tar | `51d87430caa82208c717ea7a48b366cb5dea732e9b9aa474719ccbf6dbc98f59` |
| files | `8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0` |
| test_vpn_ui_dashboard.py | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` |
| Родительский test_vpn_ui_dashboard.py | `e9c057a857f62c20e7a7d8c07d9fb6e8b43dcedf2a3391f6acece00a6b0c177b` |
| test_subscription_pipeline.py | `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` |
| release_subscription_prefix.py | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` |
| release_handoff_bundle.py | `644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Отчёт о проверке открытого списка | `036f9cd496d48dbbd1b8eb9b600fe91b08763cb2` |
| MD | `0b67864f1b5ec8f23bbe38fbf0726b66ab49dbfd9109b23345fff573864ae970` |
| JSON | `27c28f300ff21dc684a1ea90224c3e7010be7ee75f96c63371b08e6b195f1c0c` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| SHA-256 sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| Архив R4 для отрицательного контроля | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| sidebar.py · R4 | `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| sidebar.py · R5 | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| Отчёт Qt для сравнения ключей | `036f9cd496d48dbbd1b8eb9b600fe91b08763cb2` |
| DASHBOARD.xml | `59c0da841c37776ede559e5f39444e868f68f42ac2264c95373c637144fde426` |
| X11.xml | `918649b9b579464911869ab46af8a181d781d1d20fd15aec8dfe716360211bed` |
| PANEL_STATE.xml | `8dce81210042daa41b0ef9b2dea20ac0469e4b4c718d223998230b89eb63a24a` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=dcdaabedfb40fcbdb655c62d82115b24345db772
parent=195e57042d0b0854621b6ef70abe3a60ce831642
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r5-popup-retry-20261231
card=docs/handoff/P2-SUBSCRIPTION-R5-POPUP-RETRY-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p2-subscription-r5-popup-retry.bundle
pin=$(mktemp -d /var/tmp/xgw-r5-popup-retry.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" "5823730c3e242799343a09dde2ca24706f88320b" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p2-subscription-r5-popup-retry-2026-12-31-dcdaabed' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p2-subscription-r5-popup-retry-2026-12-31-dcdaabed.{md,json})"
test "$(git rev-parse "$task^")" = 036f9cd496d48dbbd1b8eb9b600fe91b08763cb2
test "$(git rev-parse "$task^^")" = 6287523a403f589e610e40453dcff4077ea3b776
test "$(git rev-parse "$task^^^")" = 6a0381af0d416fbbc0c5636c7f6fb49875094ace
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx '3cd6606dd2058954e8dc29abcef777a1638f6ee71fc2bc80a8d908fcc3278133  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-r5-popup-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r5-popup-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "6a0381af0d416fbbc0c5636c7f6fb49875094ace:docs/handoff/P2-SUBSCRIPTION-R5-POPUP-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '4e513c468ccb1ce263b01b2504d9eebb63c5ff37884a99c02b57377c62c104a3  -'
git show "6a0381af0d416fbbc0c5636c7f6fb49875094ace:docs/handoff/artifacts/xgw-p2-subscription-r5-popup.bundle" | sha256sum | grep -Fx '2af41bd7a2d4ef4997184231a5105b1e5a7eb875fe9219d78168d5eb472914b8  -'
git show "036f9cd496d48dbbd1b8eb9b600fe91b08763cb2:docs/reports/p2-subscription-r5-popup-2026-12-31-195e5704.md" | sha256sum | grep -Fx '0b67864f1b5ec8f23bbe38fbf0726b66ab49dbfd9109b23345fff573864ae970  -'
git show "036f9cd496d48dbbd1b8eb9b600fe91b08763cb2:docs/reports/p2-subscription-r5-popup-2026-12-31-195e5704.json" | sha256sum | grep -Fx '27c28f300ff21dc684a1ea90224c3e7010be7ee75f96c63371b08e6b195f1c0c  -'
git show "2c09333237d8cae1668b151e673abcab80120925:docs/handoff/P2-SUBSCRIPTION-R5-PRESS-FIX-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx 'c116ff10eee291e1389fbcfcbc4f1eea8c79e8bf016b103de76011ba2ab187bd  -'
git show "2c09333237d8cae1668b151e673abcab80120925:docs/handoff/artifacts/xgw-p2-subscription-r5-press-fix.bundle" | sha256sum | grep -Fx 'aa30a08856d73b36ce539305f9376e462b86aeb8d2d155850c7af04b4ede9c53  -'
git show "b738dcc9fbe4b1272fc74368bea87a820a1e2cab:docs/reports/p2-subscription-r5-press-fix-2026-12-31-68d80862.md" | sha256sum | grep -Fx 'cc2b4c1c5f6659d78963db8c3ec938f526300519b524a9b60225413971fb2634  -'
git show "b738dcc9fbe4b1272fc74368bea87a820a1e2cab:docs/reports/p2-subscription-r5-press-fix-2026-12-31-68d80862.json" | sha256sum | grep -Fx 'ebbe86baeb13820858b50e1d0d4dc9a7bcef94216c32a9c7d5d2950d7f48f8b0  -'
git show "ee8cb0b90fb6b30c8b6bad0a7747fde8151c8fde:docs/handoff/P2-SUBSCRIPTION-R5-PRESS-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '136d1543faf49258ab94c735c86a6c637fc88d399f6e487a3989662932364c9b  -'
git show "ee8cb0b90fb6b30c8b6bad0a7747fde8151c8fde:docs/handoff/artifacts/xgw-p2-subscription-r5-press.bundle" | sha256sum | grep -Fx 'a5a48505e23ef30b1d80fbf6e6df1bc84831cd0133d0ec0746373dc6efba0030  -'
git show "59bf5b0cf8933b97b5694ff4d59c3f31cdc2bae7:docs/reports/p2-subscription-r5-press-2026-12-31-dc1b703c.md" | sha256sum | grep -Fx 'c038216b2d8c003ff84dde6577bbd3171b481f98158c0aa65c252de687dc0c51  -'
git show "59bf5b0cf8933b97b5694ff4d59c3f31cdc2bae7:docs/reports/p2-subscription-r5-press-2026-12-31-dc1b703c.json" | sha256sum | grep -Fx '3488c08aa1197515420b4c819e27e73b4d79da6f1d01797872a6cd6b186a67f9  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx 'abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  -'
git show "195e57042d0b0854621b6ef70abe3a60ce831642:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'e9c057a857f62c20e7a7d8c07d9fb6e8b43dcedf2a3391f6acece00a6b0c177b  -'
git show "5823730c3e242799343a09dde2ca24706f88320b:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx '326c07a357b5ddbd0e220b738c4f8d54aa4860b70545f9c005a01127dfbc571f  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx '5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "d922e198b1f341eff357be49e0a46b0bc986be4d:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  -'
git show "dcdaabedfb40fcbdb655c62d82115b24345db772:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'

git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 3cd6606dd2058954e8dc29abcef777a1638f6ee71fc2bc80a8d908fcc3278133 \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=3cd6606dd2058954e8dc29abcef777a1638f6ee71fc2bc80a8d908fcc3278133" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t130')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t70')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row fix 68d8086216b5bf0b09a3b722775c17f8d34b81b3 128 68
    count_row popup "$parent" 129 69
    count_row retry "$code" 130 70
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' 42626140ae4cf6c4a7534d85bb2273eb7f799ee998598e20cac2ad9ef43f211c "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'tests/test_vpn_ui_dashboard.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$code" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py docs/helpers/release_subscription_prefix.py tests/test_subscription_pipeline.py vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
3cd6606dd2058954e8dc29abcef777a1638f6ee71fc2bc80a8d908fcc3278133  code.bundle
9b76dfea242455803e59cf8457bb84711b88040901d5c114240bc7c791d291b8  candidate.tar
51d87430caa82208c717ea7a48b366cb5dea732e9b9aa474719ccbf6dbc98f59  parent.tar
8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
PINS
~~~

Сверьте 24 источника, текущее ТЗ и бандл. В блоке D для ожидаемого отказа используется значение failure из JUnit. Для ancestry.txt сохраните три строки в порядке fix, popup, retry. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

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
    copy_input "$PRIOR_DASHBOARD" prior-DASHBOARD.xml 59c0da841c37776ede559e5f39444e868f68f42ac2264c95373c637144fde426
fi
if [[ -n ${PRIOR_X11:-} ]]; then
    copy_input "$PRIOR_X11" prior-X11.xml 918649b9b579464911869ab46af8a181d781d1d20fd15aec8dfe716360211bed
fi
if [[ -n ${PRIOR_PANEL_STATE:-} ]]; then
    copy_input "$PRIOR_PANEL_STATE" prior-PANEL_STATE.xml 8dce81210042daa41b0ef9b2dea20ac0469e4b4c718d223998230b89eb63a24a
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
entries=$(wc -l <input/sources.sha256)
(( entries >= 9 && entries <= 12 ))
printf 'INPUTS=%s MANIFEST=1 TOTAL=%s\n' "$entries" "$((entries + 1))"
sha256sum input/sources.sha256
~~~

Используйте сохранённый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, без установки пакетов. Зафиксируйте UTC и SHA-256 образа до и после. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. Обязательны девять файлов, при наличии добавьте три XML из `036f9cd496d48dbbd1b8eb9b600fe91b08763cb2`. В sources.sha256 должно быть 9–12 строк. Укажите число строк и число файлов вместе с самим списком отдельно. При наличии всех трёх XML это 12 строк и 13 файлов. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки.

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
pin=$(mktemp -d /var/tmp/xgw-r5-popup-retry.XXXXXXXX)
out="$XGW_RESULT_DIR/p2-subscription-r5-popup-retry-2026-12-31-dcdaabed"
mkdir -m 700 "$out" "$pin"/{candidate,parent,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 9b76dfea242455803e59cf8457bb84711b88040901d5c114240bc7c791d291b8 "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 51d87430caa82208c717ea7a48b366cb5dea732e9b9aa474719ccbf6dbc98f59 "$pin/input/parent.tar" | sha256sum --strict -c -
tar -xf "$pin/input/parent.tar" -C "$pin/parent"
cd "$pin/candidate"
printf '%s  %s\n' e9c057a857f62c20e7a7d8c07d9fb6e8b43dcedf2a3391f6acece00a6b0c177b "$pin/parent/tests/test_vpn_ui_dashboard.py" | sha256sum --strict -c -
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
printf '%s  %s\n' 5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c tests/test_subscription_pipeline.py | sha256sum --strict -c -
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
    cmp "$pin/$tree/tests/test_subscription_pipeline.py" "$pin/$label/checks/tests/test_subscription_pipeline.py"
}
stage r4 reference d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee candidate
stage r5 candidate d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 candidate
check_prefix() {
    local label pkg path part
    for label in r4 r5; do
        pkg="$pin/$label/prefix/opt/xgw/lib/xgw"
        for path in watch/panel.py gui/listing.py gui/pages.py watch/status.py; do
            cmp "$pkg/$path" "$pin/$label/unpacked/xgw/src/xgw/$path"
        done
        for part in backend catalog overview sidebar; do
            cmp "$pkg/_desktop/vpn_ui/xgw/$part.py" "$pin/$label/unpacked/xgw/vpn_ui/xgw/$part.py"
        done
        (
            cd "$pkg"
            sha256sum watch/panel.py gui/{listing,pages}.py watch/status.py _desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py
        ) >"$pin/$label-modules-${1:?}.sha256"
    done
    printf '%s  %s\n' 9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16 "$pin/r4/prefix/opt/xgw/lib/xgw/_desktop/vpn_ui/xgw/sidebar.py" | sha256sum --strict -c -
    printf '%s  %s\n' a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd "$pin/r5/prefix/opt/xgw/lib/xgw/_desktop/vpn_ui/xgw/sidebar.py" | sha256sum --strict -c -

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
record CONTROL "$pin/r4" offscreen "$press"
record PANEL_STATE "$pin/r5" offscreen "$pipeline"
record DASHBOARD "$pin/r5" offscreen "$dashboard"
record X11 "$pin/r5" xcb "$pipeline" "$dashboard::test_subscription_input_reaches_second_catalog" \
    "${switches[@]}" "$press" "$popup"
check_prefix after
for label in r4 r5; do
    cmp "$pin/$label-modules-before.sha256" "$pin/$label-modules-after.sha256"
    cmp tests/test_vpn_ui_dashboard.py "$pin/$label/checks/tests/test_vpn_ui_dashboard.py"
done
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

На R4 ожидаются 12 отказов с сообщением missing second subscription button. На R5 проверьте 136 случаев в DASHBOARD, 12 в PANEL_STATE и 42 в X11. В каждом режиме нужны восемь сценариев открытого списка и 12 сценариев отдельной кнопки. Восемь прежних ключей POPUP должны дать восемь записей popup_choice на платформу. При изменении сведений исходный выбор подтверждается. При перестановке допустимы выбор исходной подписки и отмена. При замене или скрытии нужна отмена. В каждом случае отмены тест снова открывает список и проверяет выбор мышью или клавиатурой. После перестановки выберите backup, после замены new, после скрытия верните backup следующим снимком и выберите его. Сохраните popup_retry для каждой отмены. Если перестановка отменяет выбор, ожидаются шесть повторов на платформу. Фикстура проверяет отсутствие POST. При сбое сохраните первый расходящийся результат, платформу, строку и доступные свойства. Диагностика только в VM.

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
cases = {key: read(pin / f"{key}.xml", Path.cwd()) for key in expected_rc}
for phase, rows in cases.items():
    exceptions = {key: row["outcome"] for key, row in rows.items() if row["outcome"] != "passed"}
    print(phase, "TOTAL", len(rows), "NON_PASS", exceptions)
steps = (pin / "steps.log").read_text().splitlines()
assert steps == [f"{key} RC={value}" for key, value in expected_rc.items()], steps
for phase, count in (("CONTROL", 12), ("PANEL_STATE", 12), ("DASHBOARD", 136), ("X11", 42)):
    rows = cases[phase]
    assert len(rows) == count
    assert all(v["outcome"] == ("failure" if phase == "CONTROL" else "passed") for v in rows.values())
    assert "IMPORTS=PREFIX" in (pin / f"{phase}.log").read_text().splitlines()
assert "missing second subscription button" in (pin / "CONTROL.log").read_text()
press = {name for name in cases["DASHBOARD"] if
         "test_vpn_ui_dashboard::test_other_subscription_refresh_during_press[" in name}
expected = {f"{refresh}-{method}" for refresh in
            ("details", "reorder", "replacement", "hidden", "third", "manual")
            for method in ("mouse", "keyboard")}
assert len(press) == 12 and {key.rsplit("[", 1)[-1][:-1] for key in press} == expected
assert cases["CONTROL"].keys() == press
popup = {name for name in cases["DASHBOARD"] if
         "test_vpn_ui_dashboard::test_subscription_popup_refresh_during_choice[" in name}
expected_popup = {f"{refresh}-{method}" for refresh in
                  ("details", "reorder", "replacement", "hidden")
                  for method in ("mouse", "keyboard")}
assert len(popup) == 8 and {key.rsplit("[", 1)[-1][:-1] for key in popup} == expected_popup
assert popup.isdisjoint(press)
assert popup <= cases["X11"].keys()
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
    assert 4 <= retries <= 6
    print(f"RETRY=PASS PHASE={phase} CHOICES=8 CANCELLED={retries} REPEATED={retries}")
assert cases["PANEL_STATE"].keys().isdisjoint(cases["DASHBOARD"])
assert cases["PANEL_STATE"].keys() <= cases["X11"].keys()
assert press <= cases["X11"].keys()
assert cases["X11"].keys() <= cases["DASHBOARD"].keys() | cases["PANEL_STATE"].keys()
assert len(cases["X11"].keys() - cases["PANEL_STATE"].keys() - press - popup) == 10
for name, count in (("DASHBOARD", 136), ("X11", 42), ("PANEL_STATE", 12)):
    prior = pin / "input" / f"prior-{name}.xml"
    if not prior.is_file():
        print(f"PRIOR_{name}=NOT_AVAILABLE")
        continue
    old = read(prior, Path.cwd())
    assert len(old) == count and all(v["outcome"] == "passed" for v in old.values())
    assert old.keys() == cases[name].keys()
    print(f"PRIOR_{name}=PASS {count}/{count}")
print("PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12 CONTROL=12")
print("POPUP=PASS MOUSE=4 KEYBOARD=4 X11=8")
print("CONTRACT=PASS DASHBOARD=136 PANEL_STATE=12 X11=42 UNIQUE=148")
PY
for name in environment.txt delta.log r4-stage.log r5-stage.log steps.log contract-check.log \
    r4-modules-before.sha256 r4-modules-after.sha256 \
    r5-modules-before.sha256 r5-modules-after.sha256 \
    {CONTROL,PANEL_STATE,DASHBOARD,X11}.{xml,log}; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
exit "$gate_rc"
~~~

При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Проверьте неизменность образа после остановки. Не публикуйте приватные файлы.

## E. Отчёт Flash

Опубликуйте `docs/reports/p2-subscription-r5-popup-retry-2026-12-31-dcdaabed.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, dashboard_py_sha256, parent_dashboard_sha256, pipeline_sha256, driver_sha256, exporter_sha256, delta_sha256, delta4_sha256 и names_sha256. Укажите SHA коммита отчёта о проверке открытого списка в prior_report_sha и хеши MD и JSON в prior_report_md_sha256 и prior_report_json_sha256. Привяжите три прежних XML к отчёту Qt `036f9cd496d48dbbd1b8eb9b600fe91b08763cb2`. Укажите SHA-256 образа, окружения, каждого входа, выходов, списков источников и SHA256SUMS, архивов R4 и R5, двух sidecar, обоих sidebar.py и списка ancestry.txt. В JSON используйте поля prior_dashboard_sha256, prior_x11_sha256, prior_panel_state_sha256, r2_sha256, r4_archive_sha256, r4_sidecar_sha256, r5_archive_sha256, r5_sidecar_sha256, reference_sidebar_sha256 и upgrade_sidebar_sha256. В отчёт перенесите строки ancestry.txt. Для R2 укажите SHA-256 `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` по прежнему отчёту. Для 18 выходов укажите SHA-256 по списку SHA256SUMS. Для каждой фазы приведите результат и RC. Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, DELTA_R4, PREFIX, CONTROL, PANEL_STATE, DASHBOARD, X11, PRESS, POPUP, RETRY, PRIOR_DASHBOARD, PRIOR_X11, PRIOR_PANEL_STATE, CONTRACT, SHUTDOWN и OVERALL. Укажите локальные поправки команд и первое отклонение. Укажите число строк sources.sha256 и общее число файлов с ним. Для каждого режима укажите восемь исходов popup_choice и число фактических отмен. В JSON передайте значения из гостевой проверки отдельно для DASHBOARD и X11 по каждому ключу. Для каждой отмены укажите popup_retry в том же XML. Укажите число успешных повторов по каждому режиму, число уникальных случаев, итог ожидаемого контроля R4 и число POST. Отдельно укажите хеши модулей каждого временного дерева до и после. Для прежних XML подтвердите полное совпадение ключей DASHBOARD 136, X11 42, PANEL_STATE 12. Укажите прежние и текущие SHA-256 отдельно. Восемь расширенных случаев входят в 148 уникальных проверок. Не прибавляйте повторные действия к числу случаев. Таблицы берите только из JUnit VM. На хосте выполняйте только операции Git, сверку SHA и перенос файлов для VM. Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути, имена подписок или токены. Завершите работу отчётом.
