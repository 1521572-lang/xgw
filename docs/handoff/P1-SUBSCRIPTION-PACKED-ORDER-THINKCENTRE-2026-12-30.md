# ThinkCentre · P1 · Порядок объявления наборов проверки архива R5

**Flash · задание `p1-subscription-packed-order-2026-12-30-5823730c` · 30 декабря 2026 года.**

[Отчёт Flash](https://github.com/1521572-lang/xgw/blob/eba130abf2c2c2daf2c24dc469df1a296514ae88/docs/reports/p1-subscription-packed-switch-2026-12-30-fb4d12d5.md) подтвердил один дефект в моём файле проверок. Я объявил `SUBSCRIPTION_INPUT` раньше `SUBSCRIPTION_CHOICES`. На строке 57 сбор остановился с NameError ещё до первого теста. На прежнем кандидате Flash подтвердила 178 сценариев Qt и оба режима архива (25/25 и 35/35). Сбор HELPER остановился до первой проверки из 83, CONTRACT остался незавершённым. У кандидата перенесены только шесть строк общей таблицы. Требуется воспроизвести ошибку родителя и заново провести весь прогон на том же архиве R5.

**Границы.** Только Flash в одноразовой VM Qt без сети. Синтетические каталоги. Запросы Qt подменены. В тесте двух подписок запрещены управляющие запросы. Рабочий шлюз, реальные подписки, служебные файлы шлюза и удалённая карточка исключены. Запрещены CI, новый допуск, наблюдение, установка, откат, выпуск и слияние. Отдельное согласие владельца на изменение рабочего R2 отсутствует. Используйте временные данные фикстуры, фиктивное ядро и каталог в tmp_path. Тест отключает запуск HTTP-сервера. Никаких запросов к настоящей панели, чтения файлов владельца или управления сервисами.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `5823730c3e242799343a09dde2ca24706f88320b` |
| Родитель BLOCKED | `fb4d12d58967dcf6493e89fd4b5f449cf20fc83b` |
| R5 до расширения стенда · legacy | `858b4a122a075760a0de92cd6543b01a98bdb49e` |
| legacy.tar | `c52e26f8d7535e6df824bd579fe3171db436597d99e7c0f236ea61202aa27b88` |
| Ref | `refs/heads/codex/subscription-packed-order-20261230` |
| SHA-256 бандла | `55f82770e77c942951ed8b3f23bd621762606816053868d8697c0ef23f2e5a8d` |
| candidate.tar | `3d001a677a07b1ab739b929450f1cab455019aa8be9ee817c0c26abef4c28824` |
| parent.tar | `d278143cabd9b9a4343a64a69acf0e3361b7ab14e674563f66fe486e630a501c` |
| Основа R4 | `d922e198b1f341eff357be49e0a46b0bc986be4d` |
| reference.tar | `c651806641b399761b26593bc1b4b0929f4d964b095ad43b94a0353483b8e0fc` |
| R5 · 2233002 байт | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| Отчёт повторной приёмки R5 | `a7888aee1994ca36e708b46e2bb47722a2ee0f94` |
| Родительский отчёт BLOCKED | `eba130abf2c2c2daf2c24dc469df1a296514ae88` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| Эталон R4 · 2 232 428 байта | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| Отчёт о фильтрах R4 | `a3d7596e15423231978f919d00198f7e937b4f4a` |
| Основа проверки R4 | `bd7db5096bd5e89d73625d618e2bc06cd36da648` |
| Отчёт о переключателе | `53f65afc2fe198f08a465b9722555dec61cabc9e` |
| SHA-256 DASHBOARD.xml | `128b620439a698ebb5565e8d5e216737ab7d10a4d04f8bfafe538bc4da3bb8b9` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=5823730c3e242799343a09dde2ca24706f88320b
parent=fb4d12d58967dcf6493e89fd4b5f449cf20fc83b
base=d922e198b1f341eff357be49e0a46b0bc986be4d
first=63ca7ddb5991f9d0aa42f66666d434e8b9617068
legacy=858b4a122a075760a0de92cd6543b01a98bdb49e
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-packed-order-20261230
card=docs/handoff/P1-SUBSCRIPTION-PACKED-ORDER-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-packed-order.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-packed-order.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-packed-order-2026-12-30-5823730c' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.{md,json})"
test "$(git rev-parse "$task^")" = eba130abf2c2c2daf2c24dc469df1a296514ae88
test "$(git rev-parse "$task^^")" = 398a29c463d2fcf9f9cadbc47e55dac506a464d0
test "$(git rev-parse "$task^^^")" = d5fe78fae1138e118551c2d54e6ef5c34e5f5942
test "$(git rev-parse "$task^^^^")" = a7888aee1994ca36e708b46e2bb47722a2ee0f94
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "d5fe78fae1138e118551c2d54e6ef5c34e5f5942:docs/handoff/P1-SUBSCRIPTION-PACKED-SWITCH-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'ac51d9defc8bc988401bf37809e02fc66a17ecbd2f338eb0e6abf6124e10c6a2  -'
git show "d5fe78fae1138e118551c2d54e6ef5c34e5f5942:docs/handoff/artifacts/xgw-p1-subscription-packed-switch.bundle" | sha256sum | grep -Fx 'dd8f20dbf143eb4d7ffe7445872b793c3710e8642bf44ace673b83d6bc983b35  -'
git show "eba130abf2c2c2daf2c24dc469df1a296514ae88:docs/reports/p1-subscription-packed-switch-2026-12-30-fb4d12d5.md" | sha256sum | grep -Fx '74e6dbd4e503a397dd652523f2a989c66918d11d51dd0b4dcc07c634cfc9dc7f  -'
git show "eba130abf2c2c2daf2c24dc469df1a296514ae88:docs/reports/p1-subscription-packed-switch-2026-12-30-fb4d12d5.json" | sha256sum | grep -Fx '14cd55427560ea01f5a140d1e616196a58cf2b38fa236ad7333def9ab6f21545  -'
git show "362cb13e81ad777ea532905c272a2cbb12dbf5f4:docs/handoff/P1-SUBSCRIPTION-SWITCH-FIXTURE-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'f8ac57748bafe32731a6047f188987e59fcdc52dcd530dfae9efce390db33885  -'
git show "362cb13e81ad777ea532905c272a2cbb12dbf5f4:docs/handoff/artifacts/xgw-p1-subscription-switch-fixture.bundle" | sha256sum | grep -Fx '7c12411e889a8feb2f0c4edfc08b8d1d8ce38d097d01b5b0a36200f922ebe8f6  -'
git show "a7888aee1994ca36e708b46e2bb47722a2ee0f94:docs/reports/p1-subscription-switch-fixture-2026-12-30-858b4a12.md" | sha256sum | grep -Fx 'f01315427d6204839119a8ab7314ff09d9bb8df720e94ea1ee1673b106a60fdc  -'
git show "a7888aee1994ca36e708b46e2bb47722a2ee0f94:docs/reports/p1-subscription-switch-fixture-2026-12-30-858b4a12.json" | sha256sum | grep -Fx '8b43e9b329d80c3c8d73f5ae48bc167f04b07eb4e2ffe80971d456f8aae468fb  -'
git show "f77dc0a03d967eebeadd57e55e09eed239e4257d:docs/handoff/P1-SUBSCRIPTION-QUICK-SWITCH-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'a97e7225f1bd3c96dd8bc4e55e33f1a43caecd7ea39f2ebcf18a0e6576ba9acf  -'
git show "f77dc0a03d967eebeadd57e55e09eed239e4257d:docs/handoff/artifacts/xgw-p1-subscription-quick-switch.bundle" | sha256sum | grep -Fx 'fea8754b96239d6569b0ff95b0ff48474bb2407d586068f4ec327c0875fe1517  -'
git show "f4425849ad560b712d483dbd7fe456baf2865fef:docs/reports/p1-subscription-quick-switch-2026-12-30-63ca7ddb.md" | sha256sum | grep -Fx '8a99171cf01669d2be4a93376e9af7d5e36451f19b76ca7def00be190db69510  -'
git show "f4425849ad560b712d483dbd7fe456baf2865fef:docs/reports/p1-subscription-quick-switch-2026-12-30-63ca7ddb.json" | sha256sum | grep -Fx '32a0277da035cea5d46fa11b678fff49103e3cf6b35633edaa7d7a2f2f9c7c8a  -'
git show "22e39a9bcdaaa14b6a483d65b30b5a75dd2d1ee5:docs/handoff/P1-SUBSCRIPTION-FILTER-REFRESH-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '40ed169983c810d8adfc9d438440b8a677dadaab3fecd06207a8c83af70d4b54  -'
git show "22e39a9bcdaaa14b6a483d65b30b5a75dd2d1ee5:docs/handoff/artifacts/xgw-p1-subscription-filter-refresh.bundle" | sha256sum | grep -Fx '8549fb4f06495925f20deb5d655f3b87428091de13a247eeaeb165154e5dc774  -'
git show "a3d7596e15423231978f919d00198f7e937b4f4a:docs/reports/p1-subscription-filter-refresh-2026-12-30-d922e198.md" | sha256sum | grep -Fx 'f9618b1ef3991cced286d5a2ab838900474983ed2c6adcc713f63e9103e4d407  -'
git show "a3d7596e15423231978f919d00198f7e937b4f4a:docs/reports/p1-subscription-filter-refresh-2026-12-30-d922e198.json" | sha256sum | grep -Fx '3acbe385d4aab0847de6f2e74836995cda012136551bd811fd2361b21b8ab225  -'
git show "19f28637587f93c05ced386dc3a7a3989c9ee9d6:docs/handoff/P1-SUBSCRIPTION-CLICK-IDS-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'a5c392f042b6649b2ff827a2fcc3bde77ee0a897af410d818f9b5442f5492fe1  -'
git show "19f28637587f93c05ced386dc3a7a3989c9ee9d6:docs/handoff/artifacts/xgw-p1-subscription-click-ids.bundle" | sha256sum | grep -Fx '82e17c7b4702df40d3850e6a83972f54d48b34a214e7d311e6431533dbaddaf3  -'
git show "1fee08790136d649c134cf5d7ad6d41c5fc7d393:docs/reports/p1-subscription-click-ids-2026-12-30-148a9ce8.md" | sha256sum | grep -Fx '658a4bb51fdd1229cc787ed8be8c77727826922c1b0092ee0db8f658fe847c76  -'
git show "1fee08790136d649c134cf5d7ad6d41c5fc7d393:docs/reports/p1-subscription-click-ids-2026-12-30-148a9ce8.json" | sha256sum | grep -Fx '2383f2fa34f3b0ea64b2b5e0d402f0313ca38e170830a5953fb40ac0d45b1b4d  -'
git show "e6443053e0530689a779ea62c78259ae192edc75:docs/handoff/P1-SUBSCRIPTION-STATE-QT-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'a323fa210c1777d923f921968ed0bc1f5ee427f54942d7bdfa0f05b5e02d0301  -'
git show "e6443053e0530689a779ea62c78259ae192edc75:docs/handoff/artifacts/xgw-p1-subscription-state-qt.bundle" | sha256sum | grep -Fx 'bf383f914e163e0cf4b8198fbe424ef0f8142da5628972f4d6813c1afc6b6ebc  -'
git show "268e1fc0069840016bf36148d72808892d83c4f1:docs/reports/p1-subscription-state-qt-2026-12-30-d8f68588.md" | sha256sum | grep -Fx 'a96f54ef9d71182288398ee8e6759defe1b33ec90e117dc9e6b608f83f7108e0  -'
git show "268e1fc0069840016bf36148d72808892d83c4f1:docs/reports/p1-subscription-state-qt-2026-12-30-d8f68588.json" | sha256sum | grep -Fx 'a3390df9ab4ef9d068dacf0ac836ca8a468ee2e0b4b0cc453239066b9bf3c1d9  -'
git show "bc322befc04c42f73f3d04411e5436cbdfaec3f9:docs/handoff/P1-SUBSCRIPTION-INSTALLED-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'd1c7ba057ca0e4d59cb85410de20cda122fcaf617147b0c491b1f83a24e55df4  -'
git show "bc322befc04c42f73f3d04411e5436cbdfaec3f9:docs/handoff/artifacts/xgw-p1-subscription-installed.bundle" | sha256sum | grep -Fx '35ec79b79441815332a364c965f8f8dfb1d180c1a0906d81253143997a8407ae  -'
git show "b65a56b1ff87e5195d348e187912b7f514fbc744:docs/reports/p1-subscription-installed-2026-12-30-8291158c.md" | sha256sum | grep -Fx '65d0a109ff5bdbf282eb3ac359491d0411c9fd85ec8dd5232d002ec878123ba3  -'
git show "b65a56b1ff87e5195d348e187912b7f514fbc744:docs/reports/p1-subscription-installed-2026-12-30-8291158c.json" | sha256sum | grep -Fx '89e00c0923cac42c3ea3f80b96fcc2b38293a62a27d5996ad1fce05a518269bb  -'
git show "33926cfa3256fe26c3d79382d0d0be309d3d3150:docs/handoff/P1-SUBSCRIPTION-CLICK-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'b70dc1b94e9d3b1d8a90c01f8f4266d5240a14d55c8ec3545c08fa2db7b4820a  -'
git show "33926cfa3256fe26c3d79382d0d0be309d3d3150:docs/handoff/artifacts/xgw-p1-subscription-click.bundle" | sha256sum | grep -Fx 'dc6ec1171969caccf89b3bac7e09d497250cfd67a7196235fab361e1211476c0  -'
git show "113606bf87f664a3243b34549e3b94456ed551f3:docs/reports/p1-subscription-click-2026-12-30-8a352eee.md" | sha256sum | grep -Fx 'ecc8c5808708c270f619e450f1c63479fba92d70502e98a353100ab35405a7e6  -'
git show "113606bf87f664a3243b34549e3b94456ed551f3:docs/reports/p1-subscription-click-2026-12-30-8a352eee.json" | sha256sum | grep -Fx '4b7a099ce784d9b760c3bb4ece1eb765711521f3e34acf9de45d207d828784be  -'
git show "99d9505f82e682fe6cce13f351123fb663d3987c:docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.json" | sha256sum | grep -Fx '52f0db1b91fd16184c835c97573df2dacffce529f687108403ea69d09d7900b3  -'
git show "99d9505f82e682fe6cce13f351123fb663d3987c:docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.md" | sha256sum | grep -Fx 'e6a842d38e0c6b1962508f2dc9036187564beedc708ad74fa9a11c85267b6adb  -'
git show "1ab4e5da3c42c9810f2e89fdd7a01e612b51640b:docs/handoff/P1-SUBSCRIPTION-POPUP-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'fd6759d25ac86e39eccb489c054eac4cff9d3a42f70bc705476e1039d88e8d21  -'
git show "1ab4e5da3c42c9810f2e89fdd7a01e612b51640b:docs/handoff/artifacts/xgw-p1-subscription-popup.bundle" | sha256sum | grep -Fx '79c40f990d826b3185cda65acf7554e92f1b11d4d769b24070324ae8994b10a5  -'
git show "2089e0c71227b25237bfb541cdfc1d04d0cefe81:docs/reports/p1-subscription-popup-2026-12-30-3f1c8f23.md" | sha256sum | grep -Fx '503e646529df6b6b3decf78378ee4037e52c724fdc63632296c629266f187552  -'
git show "2089e0c71227b25237bfb541cdfc1d04d0cefe81:docs/reports/p1-subscription-popup-2026-12-30-3f1c8f23.json" | sha256sum | grep -Fx 'f20717c18d84f95242c58f5eb2417d9c9be05f8c3f505b1643088fa7ff443dea  -'
git show "0b57647d6428aca7e368c46c2939c167a699f6d8:docs/handoff/P1-SUBSCRIPTION-INPUT-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '2dfdf95457b1e83ad92403d42027b13161dcee631d867b0c1786138d393396e2  -'
git show "0b57647d6428aca7e368c46c2939c167a699f6d8:docs/handoff/artifacts/xgw-p1-subscription-input.bundle" | sha256sum | grep -Fx '2e9606e378ec86b8075e5e5381b2e026a3241a195f1243e9aefb7ca1b4bd4728  -'
git show "d13efbf4db55995e9434e15f312333bb6a00df1d:docs/reports/p1-subscription-input-2026-12-30-726aacf2.md" | sha256sum | grep -Fx 'be7422335c5f1da3cd07d3c61e590196e29105e5af3f52ef80a6d71c1dbc7f5b  -'
git show "d13efbf4db55995e9434e15f312333bb6a00df1d:docs/reports/p1-subscription-input-2026-12-30-726aacf2.json" | sha256sum | grep -Fx '79fb6ed40f3cb89ea8b96464fe97e46fdea4b37bbf2bfc331c4576168d831a90  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = "$legacy"
test "$(git show -s --format=%P "$legacy")" = "$first"
test "$(git show -s --format=%P "$first")" = "$base"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t121')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t61')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/codex/subscription-packed-switch-20261230 | grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-packed-switch-20261230')"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = tests/test_release_archive_gui.py
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
test "$(git diff --name-only "$base" "$code" -- "${ship[@]}")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- tests/test_vpn_ui_dashboard.py vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/gui_dashboard_prefix.py docs/helpers/release_archive_panel.py tests/conftest.py tests/fixtures/gui
git diff --exit-code "$legacy" "$code" -- "${ship[@]}" tests/test_vpn_ui_dashboard.py vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_gui.py
git diff --exit-code bd7db5096bd5e89d73625d618e2bc06cd36da648 "$base" -- "${ship[@]}"
git diff --exit-code 71c85e435fd675504385b784789e14ffb08782b5 "$base" -- "${ship[@]}"
git show "53f65afc2fe198f08a465b9722555dec61cabc9e:docs/reports/p1-gui-subscription-picker-2026-12-29-71c85e43.json" | sha256sum | grep -Fx '265b6d991c311040f70c85d2691ccde47a3a66dbe13dfdaffce8dce295bf8534  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.json" | sha256sum | grep -Fx 'f166a1f45ecbb721fe2ebb6a256fd3603e01bee30f43eae9aa2681dba7057382  -'
git show "$code:tests/test_vpn_ui_dashboard.py" >"$pin/dashboard.py"
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
git diff --name-only "$source_r2" "$code" -- src/xgw/gui/listing.py vpn_ui/xgw/catalog.py vpn_ui/xgw/sidebar.py >"$pin/gui"
test "$(wc -l <"$pin/gui")" -eq 3
test "$(cat "$pin/gui")" = "$(printf 'src/xgw/gui/listing.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/sidebar.py')"
git -c tar.umask=0002 archive --format=tar -o "$pin/control.tar" "$source_r2" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git -c tar.umask=0002 archive --format=tar -o "$pin/reference.tar" "$base"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/legacy.tar" "$legacy"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
git show "$code:docs/helpers/release_subscription_prefix.py" >"$pin/prefix.py"
git show "$code:tests/test_subscription_pipeline.py" >"$pin/pipeline.py"
git diff --exit-code "$base" "$code" -- docs/helpers/release_repack.py tests/test_panel.py docs/helpers/release_subscription_prefix.py tests/test_subscription_pipeline.py docs/helpers/release_archive_delta.py docs/helpers/acceptance_test_gate.py
git show "$base:tests/test_vpn_ui_dashboard.py" >"$pin/old-dashboard.py"
git show "$parent:tests/test_vpn_ui_dashboard.py" >"$pin/parent-dashboard.py"
git show "$base:tests/test_subscription_pipeline.py" >"$pin/old-pipeline.py"
git show "$base:vpn_ui/xgw/sidebar.py" >"$pin/old-sidebar.py"
git show "$code:vpn_ui/xgw/sidebar.py" >"$pin/sidebar.py"
git show "$code:docs/helpers/release_archive_delta.py" >"$pin/archive-delta.py"
git show "$code:docs/helpers/acceptance_test_gate.py" >"$pin/gate.py"
git show "$code:docs/helpers/release_archive_gui.py" >"$pin/archive-gui.py"
git show "$parent:docs/helpers/release_archive_gui.py" >"$pin/parent-archive-gui.py"
git show "$code:tests/test_release_archive_gui.py" >"$pin/test-archive-gui.py"
git show "$parent:tests/test_release_archive_gui.py" >"$pin/parent-test-archive-gui.py"
git show "$legacy:docs/helpers/release_archive_gui.py" >"$pin/legacy-archive-gui.py"
git show "$legacy:tests/test_release_archive_gui.py" >"$pin/legacy-test-archive-gui.py"
cmp "$pin/archive-gui.py" "$pin/parent-archive-gui.py"
cmp "$pin/dashboard.py" "$pin/parent-dashboard.py"
cd "$pin"
sha256sum --strict -c - <<'PINS'
55f82770e77c942951ed8b3f23bd621762606816053868d8697c0ef23f2e5a8d  code.bundle
3d001a677a07b1ab739b929450f1cab455019aa8be9ee817c0c26abef4c28824  candidate.tar
d278143cabd9b9a4343a64a69acf0e3361b7ab14e674563f66fe486e630a501c  parent.tar
c651806641b399761b26593bc1b4b0929f4d964b095ad43b94a0353483b8e0fc  reference.tar
326c07a357b5ddbd0e220b738c4f8d54aa4860b70545f9c005a01127dfbc571f  parent-dashboard.py
c52e26f8d7535e6df824bd579fe3171db436597d99e7c0f236ea61202aa27b88  legacy.tar
511d6836fc698bac9162635d5876de3e1e54381e32f0b7b235994f76508b4828  files
fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c  control.tar
326c07a357b5ddbd0e220b738c4f8d54aa4860b70545f9c005a01127dfbc571f  dashboard.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  shutdown.py
42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2  gui
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab  prefix.py
5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c  pipeline.py
5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6  old-dashboard.py
5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c  old-pipeline.py
9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  old-sidebar.py
a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  sidebar.py
4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  archive-delta.py
d1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  gate.py
301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389  archive-gui.py
301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389  parent-archive-gui.py
6229b2f042c129ac48cca14ffab5731d6aa4567f9d223d770f6308758ba8979c  test-archive-gui.py
1dde893fe2dc69944245b5bd0254c1bca98af86ccea22d912c7547896f17e020  parent-test-archive-gui.py
ccc2a4693ee296717049fbceb0c68ed275e8e8bd80a3982114185333e513515e  legacy-archive-gui.py
0bbc796199dbe42a3586e6ea0d3d03e7fb01abb4e85b73ce90cd3b5ae4b0b405  legacy-test-archive-gui.py
PINS
~~~

Принимается точное совпадение всех SHA-256. Включая gui `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` и dashboard.py `326c07a357b5ddbd0e220b738c4f8d54aa4860b70545f9c005a01127dfbc571f`. Любая ошибка означает PIN=BLOCKED. Применять исключения или подменять пины нельзя.

Сравните со сдачей из отчёта BLOCKED. Меняется только `tests/test_release_archive_gui.py`. Вне VM выполняются действия Git и проверка входов. В госте сверьте хеши всех копий до и после проверок. В поставке и обработчике архива изменений нет. При несовпадении хотя бы одного пина немедленно остановите приёмку и оформите BLOCKED.

## B. Входы и образ

Используйте подготовленный образ Qt из принятой проверки R3. Укажите абсолютный XGW_ACCEPTED_VM_IMAGE и XGW_BASELINE_ARCHIVE к сохранённому v0.2.0. При отсутствии любого из них укажите INPUTS=BLOCKED. PRIOR_XML при наличии указывает на DASHBOARD.xml 116/116 из a7888aee. Сверьте образ и его основание по карточке стенда. Создайте новый instance-id. Передайте input через диск только для чтения и отдельный диск для результатов. KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Запишите последовательную консоль от запуска до выключения. Для сравнения прежних ключей PANEL_STATE и X11 используйте сохранённые XML задания p1-subscription-switch-fixture-2026-12-30-858b4a12, если они доступны. Новая контрольная фаза на R4 обязательна независимо от наличия старых XML. На R4 воспроизведите старые ключи без кнопки, затем четыре отказа. Прежние XML кандидата R5 нужны для сопоставления при наличии. Подмена старыми файлами из запуска BLOCKED запрещена.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar legacy.tar reference.tar parent-dashboard.py control.tar dashboard.py old-dashboard.py prefix.py pipeline.py old-pipeline.py files gui delta names old-sidebar.py sidebar.py archive-delta.py gate.py archive-gui.py parent-archive-gui.py test-archive-gui.py parent-test-archive-gui.py legacy-archive-gui.py legacy-test-archive-gui.py input/
baseline=${XGW_BASELINE_ARCHIVE:?}
[[ "$baseline" = /* && -f "$baseline" && ! -L "$baseline" ]]
test "$(stat -c %s "$baseline")" = 2210773
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$baseline" | sha256sum --strict -c -
install -m 0400 -- "$baseline" input/baseline.tar.gz
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    [[ "$PRIOR_XML" = /* && ! -L "$PRIOR_XML" ]]
    printf '%s  %s\n' 128b620439a698ebb5565e8d5e216737ab7d10a4d04f8bfafe538bc4da3bb8b9 "$PRIOR_XML" | sha256sum --strict -c -
    install -m 0400 -- "$PRIOR_XML" input/prior.xml
fi
for phase in PANEL_STATE X11; do
    case "$phase" in
        PANEL_STATE) src=${PRIOR_PANEL_STATE:-NOT_AVAILABLE}; hash=f28f2ed3b1563b127e6831258e799a4b8f3d73c8a25af3f633ab7feeb99c2f37 ;;
        X11) src=${PRIOR_X11:-NOT_AVAILABLE}; hash=c0b6dbbb92de0af2b45463e1b61384ba7bd4b6ac41a153dea69e5045837f4726 ;;
    esac
    if [[ "$src" != NOT_AVAILABLE ]]; then
        [[ "$src" = /* && -f "$src" && ! -L "$src" ]]
        printf '%s  %s\n' "$hash" "$src" | sha256sum --strict -c -
        install -m 0400 -- "$src" "input/prior-$phase.xml"
    fi
done
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
image=${XGW_ACCEPTED_VM_IMAGE:?}
[[ "$image" = /* && -f "$image" && ! -L "$image" ]]
printf '%s  %s\n' 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$image" >accepted-image.sha256
sha256sum --strict -c accepted-image.sha256
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/gui.qcow2"
~~~

## C. Изолированная VM

Сохраните все коды возврата по порядку карточки. Контроль R4 воспроизводит четыре отказа. STABLE_HELPER проверяет 78 ключей до расширения стенда. PARENT_HELPER запускает модуль с ошибкой родителя, HELPER — тот же набор с переставленной таблицей кандидата. Процессы независимы, результаты учитываются в общем контракте. Обязателен один полный прогон в чистом госте. При ошибке проверки сохраните доступные журналы и XML с отметкой места остановки. Не подменяйте входы и не вырезайте отдельные сценарии.

Подготовьте три временные установки Qt из архивов R4 (reference), родителя R5 (staged) и кандидата R5 (r5). В каталоге legacy лежат принятые исходники 858b4a12 для STABLE_HELPER и LEGACY. Исходники R4 должны находиться в reference-src. Оба запуска обработчика архива получают отдельные временные префиксы. Только во время CONTROL разрешено заменить копию сценария панели в reference/checks. Все данные синтетические, сеть отключена.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
TEST_PY="${TEST_PY:-$HOME/dns-env/bin/python}"
[[ "$TEST_PY" = /* && -x "$TEST_PY" ]]
work=$(mktemp -d /var/tmp/xgw-input.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-packed-order-2026-12-30-5823730c"
mkdir -m 700 "$out" "$work"/{candidate,reference-src,parent,legacy,tmp,home,runtime,root}
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for tree in candidate reference parent legacy; do
    src="$work/$tree"
    if [[ "$tree" == reference ]]; then src="$work/reference-src"; fi
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$src"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
sha256sum "$out/environment.txt"
for tree in reference parent candidate; do
    src="$work/$tree"
    if [[ "$tree" == reference ]]; then src="$work/reference-src"; fi
    cmp "$src/docs/helpers/release_subscription_prefix.py" "$XGW_INPUT_DIR/prefix.py"
done
cmp "$work/reference-src/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/old-dashboard.py"
cmp "$work/parent/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/parent-dashboard.py"
cmp "$work/reference-src/tests/test_subscription_pipeline.py" "$XGW_INPUT_DIR/old-pipeline.py"
cmp "$XGW_INPUT_DIR/old-pipeline.py" "$work/parent/tests/test_subscription_pipeline.py"
cmp "$work/candidate/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/dashboard.py"
cmp "$work/candidate/tests/test_subscription_pipeline.py" "$XGW_INPUT_DIR/pipeline.py"
cmp "$work/reference-src/vpn_ui/xgw/sidebar.py" "$XGW_INPUT_DIR/old-sidebar.py"
cmp "$work/candidate/vpn_ui/xgw/sidebar.py" "$XGW_INPUT_DIR/sidebar.py"
cmp "$work/candidate/docs/helpers/release_archive_delta.py" "$XGW_INPUT_DIR/archive-delta.py"
cmp "$work/candidate/docs/helpers/acceptance_test_gate.py" "$XGW_INPUT_DIR/gate.py"
cmp "$work/parent/vpn_ui/xgw/sidebar.py" "$XGW_INPUT_DIR/sidebar.py"
cmp "$work/candidate/docs/helpers/release_archive_gui.py" "$XGW_INPUT_DIR/archive-gui.py"
cmp "$work/parent/docs/helpers/release_archive_gui.py" "$XGW_INPUT_DIR/parent-archive-gui.py"
cmp "$work/candidate/tests/test_release_archive_gui.py" "$XGW_INPUT_DIR/test-archive-gui.py"
cmp "$work/parent/tests/test_release_archive_gui.py" "$XGW_INPUT_DIR/parent-test-archive-gui.py"
cmp "$work/legacy/docs/helpers/release_archive_gui.py" "$XGW_INPUT_DIR/legacy-archive-gui.py"
cmp "$work/legacy/tests/test_release_archive_gui.py" "$XGW_INPUT_DIR/legacy-test-archive-gui.py"
cmp "$work/parent/docs/helpers/release_archive_gui.py" "$work/candidate/docs/helpers/release_archive_gui.py"
cmp "$work/legacy/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/dashboard.py"
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
mkdir -m 700 "$work/repeat"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/repeat"
for tree in reference parent candidate repeat; do
    (
        if [[ "$tree" == reference ]]; then cd "$work/reference-src"; else cd "$work/$tree"; fi
        env -i HOME="$work/home" TMPDIR="$work/tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
            timeout -k 10s 5m /usr/bin/python3 -I -B docs/helpers/release_repack.py \
            --baseline "$XGW_INPUT_DIR/baseline.tar.gz" --output "$out/build-$tree" >"$out/REPACK-$tree.log" 2>&1
    )
    (cd "$out/build-$tree" && sha256sum --strict -c "$file.sha256")
done
r4="$out/build-reference/$file"
r5="$out/build-candidate/$file"
sum=d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
test "$(stat -c %s "$r4")" = 2232428
printf '%s  %s\n' "$sum" "$r4" cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599 "$r4.sha256" | sha256sum --strict -c -
cmp "$r5" "$out/build-parent/$file"
cmp "$r5.sha256" "$out/build-parent/$file.sha256"
printf '%s  %s\n' d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 "$r5" 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581 "$r5.sha256" | sha256sum --strict -c -
cmp "$r5" "$out/build-repeat/$file"
cmp "$r5.sha256" "$out/build-repeat/$file.sha256"
r5_sum=$(sha256sum "$r5" | cut -d' ' -f1)
[[ $r5_sum =~ ^[0-9a-f]{64}$ && "$r5_sum" != "$sum" ]]
sha256sum "$r4" "$r4.sha256" "$r5" "$r5.sha256" "$out/build-repeat/$file" "$out/build-repeat/$file.sha256" "$out/build-parent/$file" "$out/build-parent/$file.sha256" >"$out/archives.sha256"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$r4" --previous-sha256 "$sum" --archive "$r5" --sha256 "$r5_sum" \
    --source "$work/candidate" vpn_ui/xgw/sidebar.py | tee "$out/delta.log"
grep -Ex 'ARCHIVE_DELTA=PASS MEMBERS=[1-9][0-9]* CHANGED=1' "$out/delta.log"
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
for tree in reference parent candidate; do
    label=r5 archive="$r5" checksum="$r5_sum"
    if [[ "$tree" == reference ]]; then label=reference archive="$r4" checksum="$sum"; fi
    if [[ "$tree" == parent ]]; then label=staged archive="$out/build-parent/$file"; fi
    src="$work/$tree"
    if [[ "$tree" == reference ]]; then src="$work/reference-src"; fi
    timeout -k 15s 8m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        "$TEST_PY" -I -B -c "$setup" "$src" "$archive" "$checksum" "$work/$label" \
        2>&1 | tee "$out/$label-stage.log"
    grep -Fx PREFIX=PASS "$out/$label-stage.log"
    grep -E '^MANIFEST=MATCH FILES=[1-9][0-9]*$' "$out/$label-stage.log"
done
check_prefix() {
    local label pkg path part
    for label in reference staged r5; do
        pkg="$work/$label/prefix/opt/xgw/lib/xgw"
        for path in watch/panel.py gui/listing.py gui/pages.py watch/status.py; do
            cmp "$pkg/$path" "$work/$label/unpacked/xgw/src/xgw/$path"
        done
        for part in backend catalog overview sidebar; do
            cmp "$pkg/_desktop/vpn_ui/xgw/$part.py" "$work/$label/unpacked/xgw/vpn_ui/xgw/$part.py"
        done
        printf '%s  %s\n' 85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb "$pkg/watch/status.py" | sha256sum --strict -c -
        (
            cd "$pkg"
            sha256sum watch/panel.py gui/{listing,pages}.py watch/status.py _desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py
        ) >"$out/$label-modules-${1:?}.sha256"
    done
    sha256sum --strict -c "$out/archives.sha256"
}
check_prefix before
cmp <(grep -vF 'vpn_ui/xgw/sidebar.py' "$out/reference-modules-before.sha256") \
    <(grep -vF 'vpn_ui/xgw/sidebar.py' "$out/r5-modules-before.sha256")
cmp "$XGW_INPUT_DIR/old-sidebar.py" "$work/reference/unpacked/xgw/vpn_ui/xgw/sidebar.py"
cmp "$XGW_INPUT_DIR/sidebar.py" "$work/r5/unpacked/xgw/vpn_ui/xgw/sidebar.py"
cmp "$out/staged-modules-before.sha256" "$out/r5-modules-before.sha256"
cmp "$XGW_INPUT_DIR/sidebar.py" "$work/staged/unpacked/xgw/vpn_ui/xgw/sidebar.py"
cmp "$XGW_INPUT_DIR/parent-dashboard.py" "$work/staged/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/pipeline.py" "$work/staged/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/pipeline.py" "$work/r5/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/old-pipeline.py" "$work/reference/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/prefix.py" "$work/candidate/docs/helpers/release_subscription_prefix.py"
cmp "$XGW_INPUT_DIR/dashboard.py" "$work/r5/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/old-dashboard.py" "$work/reference/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/parent-dashboard.py" "$work/staged/checks/tests/test_vpn_ui_dashboard.py"
run_suite() (
    phase=$1 tree=$2 platform=$3
    shift 3
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    mkdir -m 700 "$work/home/$phase" "$work/runtime/$phase" "$work/tmp/$phase" || return 2
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home/$phase" \
        XDG_RUNTIME_DIR="$work/runtime/$phase" TMPDIR="$work/tmp/$phase" \
        XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "${launcher[@]}" "$TEST_PY" -I -B -c "$driver" "$work/candidate" "$tree" \
        "$out/$phase.xml" "$@" 2>&1 | tee "$out/$phase.log"
)
record() {
    local rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$1" "$rc" | tee -a "$out/steps.log"
    if ! grep -Fxq IMPORTS=PREFIX "$out/$1.log"; then
        printf '%s IMPORTS=UNVERIFIED\n' "$1" | tee -a "$out/steps.log"
    fi
}
pipeline=tests/test_subscription_pipeline.py
picker=tests/test_vpn_ui_dashboard.py::test_subscription_input_reaches_second_catalog
dashboard=tests/test_vpn_ui_dashboard.py
switches=("$dashboard::test_other_subscription_switches_without_opening_popup"
          "$dashboard::test_other_subscription_tracks_identity_across_refresh"
          "$dashboard::test_other_subscription_fits_and_keeps_literal_name")
record BASELINE "$work/reference" offscreen "$dashboard"
record BASELINE_STATE "$work/reference" offscreen "$pipeline"
record BASELINE_X11 "$work/reference" xcb "$pipeline" "$picker"
control="$work/reference/checks/$dashboard"
[[ -f "$control" && ! -L "$control" ]]
cp --remove-destination "$XGW_INPUT_DIR/dashboard.py" "$control"
cmp "$XGW_INPUT_DIR/dashboard.py" "$control"
record CONTROL "$work/reference" offscreen -k test_other_subscription_ "$dashboard"
cp --remove-destination "$XGW_INPUT_DIR/old-dashboard.py" "$control"
cmp "$XGW_INPUT_DIR/old-dashboard.py" "$control"
record PARENT_DASHBOARD "$work/staged" offscreen "$dashboard"
record PARENT_X11 "$work/staged" xcb "$pipeline" "$picker" "${switches[@]}"
record PANEL_STATE "$work/r5" offscreen "$pipeline"
record X11 "$work/r5" xcb "$pipeline" "$picker" "${switches[@]}"
record DASHBOARD "$work/r5" offscreen tests/test_vpn_ui_dashboard.py
record SIDEBAR "$work/r5" offscreen tests/test_vpn_ui_sidebar.py
record WINDOW "$work/r5" offscreen \
    tests/test_vpn_ui_window.py::test_sidebar_action_labels_fit_at_default_and_minimum_width \
    tests/test_vpn_ui_window.py::test_sidebar_source_note_reserves_wrapped_height
record PANEL "$work/r5" offscreen \
    tests/test_panel.py::test_state_shows_servers_by_subscription_and_no_secrets \
    tests/test_panel.py::test_mobile_group_consent_and_aliases_across_subscriptions \
    tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels \
    tests/test_panel.py::test_current_feed_wins_over_old_core_but_incomplete_feed_can_fall_back
# Run the helper contracts on the three pinned trees. Archive acceptance below uses
# a new temporary prefix and a separate interpreter for every group.
archive_phase() (
    phase=$1 tree=$2
    shift 2
    cd "$work/$tree" || return 2
    mkdir -m 700 "$work/home/$phase" "$work/runtime/$phase" "$work/tmp/$phase" || return 2
    timeout -k 15s 30m env -i HOME="$work/home/$phase" TMPDIR="$work/tmp/$phase" \
        XDG_RUNTIME_DIR="$work/runtime/$phase" LANG=C.UTF-8 PATH=/usr/bin:/bin \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        PYTHONPATH="$work/$tree:$work/$tree/src" "$TEST_PY" -B -P "$@" \
        2>&1 | tee "$out/$phase.log"
)
archive_record() {
    local rc=0
    archive_phase "$@" || rc=$?
    printf '%s RC=%s\n' "$1" "$rc" | tee -a "$out/steps.log"
}
# Parent is expected to stop at collection. Use separate interpreters for each tree.
for tree in legacy parent candidate; do
    case "$tree" in
        legacy) label=STABLE_HELPER ;;
        parent) label=PARENT_HELPER ;;
        candidate) label=HELPER ;;
    esac
    archive_record "$label" "$tree" -m pytest -c /dev/null --rootdir="$work/$tree" \
        -p no:cacheprovider --import-mode=importlib --tb=short --color=no -ra \
        --junitxml="$out/$label.xml" tests/test_release_archive_gui.py
done
archive_record LEGACY legacy -m docs.helpers.release_archive_gui \
    --archive "$r5" --sha256 "$r5_sum" --output "$out/legacy" --subscription-input
archive_record RELEASE candidate -m docs.helpers.release_archive_gui \
    --archive "$r5" --sha256 "$r5_sum" --output "$out/release" --subscription-switch
cmp "$XGW_INPUT_DIR/gate.py" "$work/candidate/docs/helpers/acceptance_test_gate.py"
check_prefix after
(cd "$out" && sha256sum legacy/*.{xml,log} release/*.{xml,log} >packed.sha256 && sha256sum --strict -c packed.sha256) || printf "%s\n" PACKED_HASHES=INCOMPLETE
cmp "$out/r5-modules-before.sha256" "$out/r5-modules-after.sha256"
cmp "$out/staged-modules-before.sha256" "$out/staged-modules-after.sha256"
cmp "$out/reference-modules-before.sha256" "$out/reference-modules-after.sha256"
cmp "$XGW_INPUT_DIR/pipeline.py" "$work/r5/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/old-pipeline.py" "$work/reference/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/prefix.py" "$work/candidate/docs/helpers/release_subscription_prefix.py"
cmp "$XGW_INPUT_DIR/archive-delta.py" "$work/candidate/docs/helpers/release_archive_delta.py"
cmp "$work/candidate/docs/helpers/release_archive_gui.py" "$XGW_INPUT_DIR/archive-gui.py"
cmp "$work/parent/docs/helpers/release_archive_gui.py" "$XGW_INPUT_DIR/parent-archive-gui.py"
cmp "$work/candidate/tests/test_release_archive_gui.py" "$XGW_INPUT_DIR/test-archive-gui.py"
cmp "$work/parent/tests/test_release_archive_gui.py" "$XGW_INPUT_DIR/parent-test-archive-gui.py"
cmp "$work/legacy/docs/helpers/release_archive_gui.py" "$XGW_INPUT_DIR/legacy-archive-gui.py"
cmp "$work/legacy/tests/test_release_archive_gui.py" "$XGW_INPUT_DIR/legacy-test-archive-gui.py"
cmp "$work/parent/docs/helpers/release_archive_gui.py" "$work/candidate/docs/helpers/release_archive_gui.py"
cmp "$work/legacy/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/dashboard.py"
cmp "$XGW_INPUT_DIR/dashboard.py" "$work/r5/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/old-dashboard.py" "$work/reference/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/old-sidebar.py" "$work/reference/unpacked/xgw/vpn_ui/xgw/sidebar.py"
cmp "$XGW_INPUT_DIR/sidebar.py" "$work/r5/unpacked/xgw/vpn_ui/xgw/sidebar.py"
cmp "$XGW_INPUT_DIR/parent-dashboard.py" "$work/staged/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/sidebar.py" "$work/staged/unpacked/xgw/vpn_ui/xgw/sidebar.py"
unset PYTHONOPTIMIZE
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' | tee "$out/contract-check.log"
import sys
assert __debug__, "contract requires assertions"
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
import xml.etree.ElementTree as ET
out, inputs = map(Path, sys.argv[1:])
steps = (out / "steps.log").read_text().splitlines()
expected = {"BASELINE": 112, "BASELINE_STATE": 12, "BASELINE_X11": 18, "CONTROL": 4,
            "PARENT_DASHBOARD": 116, "PARENT_X11": 22,
            "PANEL_STATE": 12, "X11": 22, "DASHBOARD": 116, "SIDEBAR": 44, "WINDOW": 2, "PANEL": 4,
            "STABLE_HELPER": 78, "PARENT_HELPER": 1, "HELPER": 83, "LEGACY": None, "RELEASE": None}
codes = {"CONTROL": 1, "PARENT_HELPER": 2}
negative = set(codes)
assert steps == [name + f" RC={codes.get(name, 0)}" for name in expected], steps

def passed(xml, count):
    rows = read(xml, Path.cwd())
    assert len(rows) == count and all(row["outcome"] == "passed" for row in rows.values()), xml
    return set(rows)

cases = {name: passed(out / (name + ".xml"), count) for name, count in expected.items() if count is not None and name not in negative}
def names(keys):
    return {key.split("::")[-1] for key in keys}

new = {f"test_panel_state_reaches_second_subscription[{reply}-{method}]"
       for reply in ["live", "stale", "waiting", "mobile"] for method in ["keyboard", "mouse"]}
old = {f"test_subscription_input_reaches_second_catalog[{item}]" for item in ["live-keyboard", "live-mouse", "stale-keyboard", "stale-mouse", "unmeasured-keyboard", "unmeasured-mouse"]}
extra = {f"test_second_subscription_survives_filter_and_refresh[{initial}-{view}]"
         for initial in ["stale", "waiting"] for view in ["countries", "subscriptions"]}
assert len(extra) == 4 and len(new) == 8 and len(old) == 6
switches = {f"test_other_subscription_switches_without_opening_popup[{method}]" for method in ["mouse", "keyboard"]}
switches.update({"test_other_subscription_tracks_identity_across_refresh", "test_other_subscription_fits_and_keeps_literal_name"})
added = cases["DASHBOARD"] - cases["BASELINE"]
assert cases["BASELINE"] <= cases["DASHBOARD"] and len(added) == 4 and names(added) == switches
control = read(out / "CONTROL.xml", Path.cwd())
assert set(control) == added and all(row["outcome"] == "failure" for row in control.values())
failures = ET.parse(out / "CONTROL.xml").findall(".//testcase/failure")
assert len(failures) == 4 and all("missing second subscription button" in (node.text or "") for node in failures)
print("CONTROL=EXPECTED_FAILURES 4/4")
assert names(cases["BASELINE_STATE"]) == new | extra
assert names(cases["BASELINE_X11"]) == new | extra | old
assert cases["PANEL_STATE"] == cases["BASELINE_STATE"]
assert cases["X11"] == cases["BASELINE_X11"] | added
assert cases["PANEL_STATE"] <= cases["X11"]
assert cases["X11"] - cases["PANEL_STATE"] == {
    key for key in cases["DASHBOARD"] if key.split("::")[-1] in old | switches
}
unique = set().union(*(cases[phase] for phase in ("DASHBOARD", "PANEL", "PANEL_STATE", "SIDEBAR", "WINDOW")))
assert len(unique) == 178 and cases["X11"] <= unique
assert len(cases["BASELINE"] | cases["PANEL"] | cases["BASELINE_STATE"]) == 128
assert cases["DASHBOARD"] == cases["PARENT_DASHBOARD"]
assert cases["X11"] == cases["PARENT_X11"]
parent_xml = ET.parse(out / "PARENT_HELPER.xml")
parent_rows = parent_xml.findall(".//testcase")
assert len(parent_rows) == 1
errors = parent_rows[0].findall("error")
assert len(errors) == 1 and not parent_rows[0].findall("failure")
assert not parent_rows[0].findall("skipped")
parent_log = (out / "PARENT_HELPER.log").read_text()
fault = "NameError: name 'SUBSCRIPTION_CHOICES' is not defined"
assert "ERROR collecting tests/test_release_archive_gui.py" in parent_log and "1 error" in parent_log
for evidence in (parent_log, "".join(errors[0].itertext())):
    assert fault in evidence and "tests/test_release_archive_gui.py:57" in evidence
    assert "SUBSCRIPTION_INPUT = SUBSCRIPTION_CHOICES +" in evidence
print("PARENT_HELPER=EXPECTED_COLLECTION_ERROR RC=2 LINE=57")
helper_added = cases["HELPER"] - cases["STABLE_HELPER"]
assert cases["STABLE_HELPER"] <= cases["HELPER"] and len(helper_added) == 5
assert all("subscription-switch-" in key for key in helper_added)
assert len({key.split("::")[-1].partition("[")[0] for key in helper_added}) == 1
assert unique.isdisjoint(cases["HELPER"])
print("HELPER=PASS STABLE=78 CURRENT=83 NEW=5")

dashboard = cases["BASELINE"]
for control, phase in (("PANEL_STATE", "PANEL_STATE"), ("X11", "X11")):
    prior = inputs / ("prior-" + phase + ".xml")
    if prior.is_file():
        assert cases[control] == passed(prior, expected[control])
        print("PRIOR_" + phase + "=PASS", expected[control])
    else:
        print("PRIOR_" + phase + "=NOT_AVAILABLE")
    print(control, "PRESERVED", len(cases[control]), "ADDED", len(cases[phase] - cases[control]))
prior = inputs / "prior.xml"
if prior.is_file():
    assert dashboard == passed(prior, 116)
    print("PRIOR_XML=PASS 116/116")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
assert not (cases["BASELINE"] & cases["PANEL_STATE"])
def packed(label, phases, count):
    directory = out / label.lower()
    summary = (out / (label + ".log")).read_text().splitlines()
    assert summary.count("PACKED_GUI=PASS") == 1
    assert summary.count("PREFIX=PASS") == 1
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
        assert nodes <= names(cases["DASHBOARD"]), tag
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
base = dict(list(manifest.items())[:2])
legacy = dict(base)
fresh = dict(base)
for suffix in ("", "_X11"):
    for index, (tag, nodes) in enumerate(list(manifest.items())[2:]):
        fresh[tag + suffix] = nodes
        if index < 4:
            legacy[tag + suffix] = nodes
parent = packed("LEGACY", legacy, 25)
candidate = packed("RELEASE", fresh, 35)
assert len(parent) == 10 and len(candidate) == 18
assert all(candidate[tag] == keys for tag, keys in parent.items())
for tag in list(manifest)[2:]:
    assert candidate[tag] == candidate[tag + "_X11"]
new_keys = set().union(*(candidate[k] for k in candidate.keys() - parent.keys()))
assert len(new_keys) == 5
assert names(new_keys) == switches | manifest["PACKED_SUBSCRIPTION_DIRECTORY"]
assert len(set().union(*candidate.values())) == 21
assert names(set().union(*candidate.values())) <= names(cases["DASHBOARD"])
assert (out / "packed.sha256").is_file()
print("PACKED=PASS LEGACY=25 SWITCH=35 DISTINCT=21 EXTRA=5 BACKENDS=2")
print("CONTRACT=PASS UNIQUE=178 PRESERVED=128 X11=22 HELPER=83 COMBINED=261 REPAIRS=1 REPRODUCED=1")
PY
test "$(wc -l <"$out/packed.sha256")" -eq 56
(cd "$out" && sha256sum --strict -c packed.sha256)
(cd "$out" && sha256sum *.xml *.log *modules-*.sha256 archives.sha256 packed.sha256 >results.sha256 && sha256sum --strict -c results.sha256)
sha256sum "$out/packed.sha256" "$out/results.sha256" "$out/steps.log"
~~~

**Условия приёмки.** Только во временных префиксах изолированной VM. Фаза CONTROL на R4 даёт 4/4 прежних ожидаемых отказа RC=1. Отдельно PARENT_HELPER воспроизводит ровно один отказ при сборе на родителе, RC=2, NameError на строке 57 по SUBSCRIPTION_CHOICES, ноль выполненных сценариев. Ошибка другого типа, пропуски или ошибка инфраструктуры блокируют приёмку. Кандидат должен сохранить все 78 ключей STABLE_HELPER, добавить ровно пять вариантов subscription-switch и успешно завершить HELPER 83/83. Требуются 178 сценариев Qt по прежним ключам, X11 22/22, DASHBOARD 116/116, PANEL_STATE 12/12 и 261 уникальный ключ вместе с HELPER. Все остальные фазы обязаны иметь RC=0.

1. Воспроизведите старый режим `--subscription-input` на принятом legacy и новый `--subscription-switch` отдельно у кандидата. Архив R5 в обоих случаях берётся из одной сборки с закреплёнными хешами архива и sidecar. Легенда LEGACY требует 10 групп, 25 проверок, 16 разных ключей. RELEASE требует 18 групп, 35 проверок, 21 разный ключ. Обязательны все прежние идентификаторы, пять новых в обоих режимах, отсутствие лишних фаз, проверка байтов и импортов. DASHBOARD и X11 родителя должны повторить приёмку R5. Изменения рабочего приложения исключены.
2. Два каталога имеют по серверу. Проверьте видимость 1/2 и 2/2 при закрытом выборе, отсутствие раскрытия меню и ровно одну смену строки мышью и с клавиатуры. Ноль ответов у второго сохраняет каталог. Поиск первого очищается, фильтр сохраняется, обратный переход меняет подпись кнопки. Проверяйте также обычный выбор в открытом списке при свежем ответе, старом замере и отсутствии замера.
3. Установите обратный порядок двух подписок, оставив отдельный ручной источник на время его выбора. Затем вернитесь к резервной и уберите только ручной источник. Выбор сохраняется. Кнопка скрывается в полном перечне подписок, на ручном источнике, при одной и трёх подписках. При скрытии первой не должно остаться её имени в подсказке или доступном имени. Нажатие скрытой кнопки не переключает каталог. Проверьте ширины 280 и 200, амперсанд и длинное имя, переход в компактный режим и обратно.
4. В двух режимах проверьте отдельную подписку, где осталась только запись мобильной группы. При отключённой группе видна подпись второй подписки и обычный выбор скрытой записи невозможен. После её скрытия исчезают подпись и подсказка. Действия выполняются мышью и с клавиатуры только на синтетических данных. Укажите отсутствие управляющих POST. Данные и снимки реального интерфейса запрещены.
5. В предыдущем отчёте родительский запуск остановился на проверке кодов фаз. Согласуйте все 15 корневых XML (12 фаз Qt с CONTROL и три фазы обработчика) и 28 пар журналов и XML из архивных префиксов, выполните CONTRACT до завершающей строки. Сохраните `packed.sha256` из 56 строк до анализа JUnit, даже при дальнейшем отказе, а также `results.sha256`, журналы и XML приватно. Файлы `packed.sha256` и `results.sha256` должны пройти строгую проверку. Закройте VM независимо от результата. Обновление хоста в эту задачу не входит.

После любого исхода штатно выключите гостя. Дождитесь QEMU в запустившей его оболочке. Передайте фактический QEMU_RC и путь к журналу XGW_SERIAL_LOG. На хосте выполните контроль только после остановки гостя.

~~~bash
set -euo pipefail
cd "$pin"
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/gui.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" | tee "$pin/SHUTDOWN.json"
sha256sum --strict -c accepted-image.sha256
sha256sum IMAGE-CHECK.log SHUTDOWN.json
~~~

## D. Результат

Одним коммитом с `[skip ci]` опубликуйте `docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.md` и одноимённый JSON в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, legacy, legacy_tar_sha256, legacy_archive_gui_py_sha256, legacy_test_archive_gui_sha256, reference, reference_tar_sha256, parent_dashboard_sha256, files_sha256, gui_sha256, control_tar_sha256, dashboard_py_sha256, delta_sha256, names_sha256, driver_sha256, pipeline_sha256, old_dashboard_sha256 (R4), old_pipeline_sha256, prior_report_sha=eba130abf2c2c2daf2c24dc469df1a296514ae88, prior_report_md_sha256=74e6dbd4e503a397dd652523f2a989c66918d11d51dd0b4dcc07c634cfc9dc7f, prior_report_json_sha256=14cd55427560ea01f5a140d1e616196a58cf2b38fa236ad7333def9ab6f21545. Укажите полные SHA-256 входов, образа, архивов R4 и трёх сборок R5, sidecar, манифеста, модулей до и после, XML и журналов. Отдельно укажите PIN, TARGET_HEADS, INPUTS, IMAGE, PACKAGES, REPACK, PREFIX, IMPORTS, ARCHIVE_DELTA, REPEAT, BASELINE, BASELINE_STATE, BASELINE_X11, CONTROL, PARENT_DASHBOARD, PARENT_X11, PARENT_HELPER, HELPER, LEGACY, RELEASE, SIDEBAR, WINDOW, PANEL_STATE, X11, DASHBOARD, PANEL, PRIOR_XML, CONTRACT, SHUTDOWN, OVERALL. Для отсутствующего прежнего XML допустим NOT_AVAILABLE. В случае ошибки запишите первую причину, точную фазу и идентификатор сценария. Сохраните локально XML и логи. На GitHub разрешены только обезличенные счётчики и хеши. Не публикуйте данные панели, файлы состояния, журналы, ссылки, имена подписок или пути хоста. Укажите legacy=858b4a122a075760a0de92cd6543b01a98bdb49e, reference=d922e198b1f341eff357be49e0a46b0bc986be4d, sidecar и значения archive_gui_py_sha256, parent_archive_gui_py_sha256, test_archive_gui_sha256, parent_test_archive_gui_sha256, packed.sha256 и хеши всех сборок, состояние предыдущих XML R5, результат сравнения идентификаторов и счётчик управляющих запросов. Первая причина при остановке обязательна.

В JSON запишите ровно один раз строку `"candidate": "5823730c3e242799343a09dde2ca24706f88320b"`, продублируйте её в `candidate_sha`. Счётчики фаз вынесите в `phases`. Для PRIOR_XML, PRIOR_PANEL_STATE и PRIOR_X11 укажите отдельно доступность и сопоставление прежних XML, включая контроль по ключам. Приведите полные SHA-256 15 отдельных JUnit в корне результатов, steps.log, contract-check.log, 28 JUnit архива, 28 журналов фаз, обеих сводок обработчика, packed.sha256 и sources.sha256. Сверьте коды фаз, группы, ключи и счётчики. Только CONTROL должен вернуть 1 с четырьмя заданными отказами. PARENT_HELPER должен вернуть 2 только на прежнем NameError. В JSON задайте old_dashboard_sha256 по R4, parent_dashboard_sha256 по родителю fb4d12d5, candidate_sha по новому коммиту. Зафиксируйте отдельные результаты LEGACY, RELEASE, PACKED, STABLE_HELPER, PARENT_HELPER и HELPER. Приложите причину первой ошибки при остановке. Включите legacy=858b4a122a075760a0de92cd6543b01a98bdb49e, legacy_tar_sha256, legacy_archive_gui_py_sha256, legacy_test_archive_gui_sha256 и хеши всех входов, включая образ и прежние XML. Для каждого из 28 архивных XML и каждого из 28 журналов укажите полный SHA-256 по имени. Обозначьте количество 56. Одного агрегата или префикса недостаточно. Включите SHA-256 LEGACY.log, RELEASE.log, results.sha256 и обоих файлов PARENT_HELPER. Для CONTRACT обязательны RC=0, непустой contract-check.log и соответствие фактическому набору. Укажите любые локальные поправки команд и сохраняйте исходные результаты. В дополнение перечислите все файлы обоих каталогов обработчика с хешами, в том числе дополнительные файлы диагностики, если они обнаружатся. Число пар не выводить из подписи агрегата. Требуются 28 XML и 28 логов по перечню контракта, без посторонних записей в папках legacy и release.
DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED. OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Даже при PASS завершите работу отчётом. Изменения рабочего R2 требуют отдельного согласования владельца.
