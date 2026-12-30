# ThinkCentre · P1 · Щелчок по второй подписке с разными именами источников

**Flash · задание `p1-subscription-click-ids-2026-12-30-148a9ce8` · 30 декабря 2026 года.**

[Отчёт Flash](https://github.com/1521572-lang/xgw/blob/268e1fc0069840016bf36148d72808892d83c4f1/docs/reports/p1-subscription-state-qt-2026-12-30-d8f68588.md) зафиксировал отказ до нажатия кнопки мыши. Первая строка автономной панели имеет ключ `sub:main`, а помощник ожидал `sub:primary` из демонстрационного набора. Исправление передаёт обоим вызовам собственные ожидаемые идентификаторы. Обязательны проверка роли обеих строк, попадание в центр второй, настоящий щелчок, одно событие выбора и закрытие окна. Сохраните оба разных набора данных. Кандидат изменяет ровно два файла тестов.

**Границы.** Только Flash в одноразовой VM Qt без сети. Синтетические каталоги. Запросы Qt подменены. В тесте двух подписок запрещены управляющие запросы. Рабочий шлюз, реальные подписки, служебные файлы шлюза и удалённая карточка исключены. Запрещены CI, новый допуск, наблюдение, установка, откат, выпуск и слияние. Отдельное согласие владельца на изменение рабочего R2 отсутствует. Используйте временные данные фикстуры, фиктивное ядро и каталог в tmp_path. Тест отключает запуск HTTP-сервера. Никаких запросов к настоящей панели, чтения файлов владельца или управления сервисами.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `148a9ce89c691594c3ed4e75352d3b4af235d04a` |
| Родитель | `d8f685889c97872b7f3563e0e6a33a440b173518` |
| Ref | `refs/heads/codex/subscription-click-ids-20261230` |
| SHA-256 бандла | `82e17c7b4702df40d3850e6a83972f54d48b34a214e7d311e6431533dbaddaf3` |
| candidate.tar | `19e1cb28d2ac8ea4155bbaf74520116624ba59cde3a9feffec6acc9ff5e6e131` |
| parent.tar | `c4a1173d15684b35238964e446af9300ae930d9c0a8406f3415e53126ecae273` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R4 · 2 232 428 байта | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| Отчёт о сбое до щелчка | `268e1fc0069840016bf36148d72808892d83c4f1` |
| Основа проверки R4 | `bd7db5096bd5e89d73625d618e2bc06cd36da648` |
| Отчёт о переключателе | `53f65afc2fe198f08a465b9722555dec61cabc9e` |
| SHA-256 DASHBOARD.xml | `f0bd50e823b8f06b4a74eeba923de2e5b3bf24cff4e4aedbae0b7afde9f268e9` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=148a9ce89c691594c3ed4e75352d3b4af235d04a
parent=d8f685889c97872b7f3563e0e6a33a440b173518
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-click-ids-20261230
card=docs/handoff/P1-SUBSCRIPTION-CLICK-IDS-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-click-ids.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-click-ids.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-click-ids-2026-12-30-148a9ce8' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-click-ids-2026-12-30-148a9ce8.{md,json})"
test "$(git rev-parse "$task^")" = 268e1fc0069840016bf36148d72808892d83c4f1
test "$(git rev-parse "$task^^")" = 8cb1785e7fa1068c3c98f36ce9a8fdb5e1ed0936
test "$(git rev-parse "$task^^^")" = e6443053e0530689a779ea62c78259ae192edc75
test "$(git rev-parse "$task^^^^")" = b65a56b1ff87e5195d348e187912b7f514fbc744
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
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
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t116')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t56')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'tests/test_subscription_pipeline.py\ntests/test_vpn_ui_dashboard.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --exit-code bd7db5096bd5e89d73625d618e2bc06cd36da648 "$code" -- "${ship[@]}"
git diff --exit-code 71c85e435fd675504385b784789e14ffb08782b5 "$code" -- "${ship[@]}"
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
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
git show "$code:docs/helpers/release_subscription_prefix.py" >"$pin/prefix.py"
git show "$code:tests/test_subscription_pipeline.py" >"$pin/pipeline.py"
git diff --exit-code "$parent" "$code" -- docs/helpers/release_repack.py tests/test_panel.py docs/helpers/release_subscription_prefix.py
git show "$parent:tests/test_vpn_ui_dashboard.py" >"$pin/old-dashboard.py"
git show "$parent:tests/test_subscription_pipeline.py" >"$pin/old-pipeline.py"
sha256sum --strict -c - <<'PINS'
82e17c7b4702df40d3850e6a83972f54d48b34a214e7d311e6431533dbaddaf3  code.bundle
19e1cb28d2ac8ea4155bbaf74520116624ba59cde3a9feffec6acc9ff5e6e131  candidate.tar
c4a1173d15684b35238964e446af9300ae930d9c0a8406f3415e53126ecae273  parent.tar
3bf5cd2097117359e772070a41ba73f50904616e7f872944f08a330c1dbe1802  files
fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c  control.tar
5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6  dashboard.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  shutdown.py
42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2  gui
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab  prefix.py
fee07b5520fbac37dc90604b3bd9dca3cdf0805beb940ede590f64aaaec00f9a  pipeline.py
d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4  old-dashboard.py
8a2bbe77992a41b0c12b1551eafcf7cfed0fbd7c88ad4a9ce9e9d2de22bcab62  old-pipeline.py
PINS
~~~

Принимается точное совпадение всех SHA-256. Включая gui `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` и dashboard.py `5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6`. Любая ошибка означает PIN=BLOCKED. Применять исключения или подменять пины нельзя.

Контроль и кандидат используют две независимые временные установки одного и того же архива R4. Исходная проверка должна воспроизвести точное несовпадение до щелчка. В кандидате требуется повторная проверка обоих сценариев ввода.

## B. Входы и образ

Используйте подготовленный образ Qt из принятой проверки R3. Укажите абсолютный XGW_ACCEPTED_VM_IMAGE и XGW_BASELINE_ARCHIVE к сохранённому v0.2.0. При отсутствии любого из них укажите INPUTS=BLOCKED. PRIOR_XML при наличии указывает на DASHBOARD.xml 112/112 из 268e1fc0. Сверьте образ и его основание по карточке стенда. Создайте новый instance-id. Передайте input через диск только для чтения и отдельный диск для результатов. KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Запишите последовательную консоль от запуска до выключения.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar control.tar dashboard.py old-dashboard.py prefix.py pipeline.py old-pipeline.py gui delta names input/
baseline=${XGW_BASELINE_ARCHIVE:?}
[[ "$baseline" = /* && -f "$baseline" && ! -L "$baseline" ]]
test "$(stat -c %s "$baseline")" = 2210773
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$baseline" | sha256sum --strict -c -
install -m 0400 -- "$baseline" input/baseline.tar.gz
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    [[ "$PRIOR_XML" = /* && ! -L "$PRIOR_XML" ]]
    printf '%s  %s\n' f0bd50e823b8f06b4a74eeba923de2e5b3bf24cff4e4aedbae0b7afde9f268e9 "$PRIOR_XML" | sha256sum --strict -c -
    install -m 0400 -- "$PRIOR_XML" input/prior.xml
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
image=${XGW_ACCEPTED_VM_IMAGE:?}
[[ "$image" = /* && -f "$image" && ! -L "$image" ]]
printf '%s  %s\n' 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$image" >accepted-image.sha256
sha256sum --strict -c accepted-image.sha256
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/gui.qcow2"
~~~

## C. Изолированная VM

Каждая фаза должна дать отдельный протокол. Выполните доступные фазы независимо от результата контроля. В кандидате запрещены пропуски, падения и замена набора сценариев после запуска. Для выявления сбоев нужен один полный прогон по порядку карточки.

На обоих стендах внутри одной VM используйте архив R4 из REPACK. Подготовьте независимые префиксы. Пакеты приложения и код панели должны загружаться из соответствующей временной установки. Каждый запуск получает свой процесс и временный каталог. Изменять фикстуры, пользоваться прежними XML вместо нового прогона и перезапускать упавшие проверки до успеха запрещено.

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
out="$XGW_RESULT_DIR/p1-subscription-click-ids-2026-12-30-148a9ce8"
mkdir -m 700 "$out" "$work"/{candidate,parent,tmp,home,runtime,root}
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for tree in candidate parent; do
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
sha256sum "$out/environment.txt"
for tree in parent candidate; do
    cmp "$work/$tree/docs/helpers/release_subscription_prefix.py" "$XGW_INPUT_DIR/prefix.py"
done
cmp "$work/parent/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/old-dashboard.py"
cmp "$work/parent/tests/test_subscription_pipeline.py" "$XGW_INPUT_DIR/old-pipeline.py"
cmp "$work/candidate/tests/test_vpn_ui_dashboard.py" "$XGW_INPUT_DIR/dashboard.py"
cmp "$work/candidate/tests/test_subscription_pipeline.py" "$XGW_INPUT_DIR/pipeline.py"
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
env -i HOME="$work/home" TMPDIR="$work/tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
    timeout -k 10s 5m /usr/bin/python3 -I -B docs/helpers/release_repack.py \
    --baseline "$XGW_INPUT_DIR/baseline.tar.gz" --output "$out/archive" >"$out/REPACK.log" 2>&1
r4="$out/archive/$file"
sum=d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
test "$(stat -c %s "$r4")" = 2232428
printf '%s  %s\n' "$sum" "$r4" cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599 "$r4.sha256" | sha256sum --strict -c -
(cd "$out/archive" && sha256sum --strict -c "$file.sha256")
sha256sum "$r4" "$r4.sha256" >"$out/archives.sha256"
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
for tree in parent candidate; do
    label=r4
    if [[ "$tree" == parent ]]; then label=reference; fi
    timeout -k 15s 8m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        "$TEST_PY" -I -B -c "$setup" "$work/$tree" "$r4" "$sum" "$work/$label" \
        2>&1 | tee "$out/$label-stage.log"
    grep -Fx PREFIX=PASS "$out/$label-stage.log"
    grep -E '^MANIFEST=MATCH FILES=[1-9][0-9]*$' "$out/$label-stage.log"
done
check_prefix() {
    local label pkg path part
    for label in reference r4; do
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
cmp "$out/reference-modules-before.sha256" "$out/r4-modules-before.sha256"
cmp "$XGW_INPUT_DIR/pipeline.py" "$work/r4/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/old-pipeline.py" "$work/reference/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/prefix.py" "$work/candidate/docs/helpers/release_subscription_prefix.py"
cmp "$XGW_INPUT_DIR/dashboard.py" "$work/r4/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/old-dashboard.py" "$work/reference/checks/tests/test_vpn_ui_dashboard.py"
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
record BASELINE "$work/reference" offscreen "$pipeline"
record BASELINE_X11 "$work/reference" xcb "$pipeline" "$picker"
record PANEL_STATE "$work/r4" offscreen "$pipeline"
record X11 "$work/r4" xcb "$pipeline" "$picker"
record DASHBOARD "$work/r4" offscreen tests/test_vpn_ui_dashboard.py
record PANEL "$work/r4" offscreen \
    tests/test_panel.py::test_state_shows_servers_by_subscription_and_no_secrets \
    tests/test_panel.py::test_mobile_group_consent_and_aliases_across_subscriptions \
    tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels \
    tests/test_panel.py::test_current_feed_wins_over_old_core_but_incomplete_feed_can_fall_back
check_prefix after
cmp "$out/r4-modules-before.sha256" "$out/r4-modules-after.sha256"
cmp "$out/reference-modules-before.sha256" "$out/reference-modules-after.sha256"
cmp "$XGW_INPUT_DIR/pipeline.py" "$work/r4/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/old-pipeline.py" "$work/reference/checks/tests/test_subscription_pipeline.py"
cmp "$XGW_INPUT_DIR/prefix.py" "$work/candidate/docs/helpers/release_subscription_prefix.py"
cmp "$XGW_INPUT_DIR/dashboard.py" "$work/r4/checks/tests/test_vpn_ui_dashboard.py"
cmp "$XGW_INPUT_DIR/old-dashboard.py" "$work/reference/checks/tests/test_vpn_ui_dashboard.py"
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' | tee "$out/contract-check.log"
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

out, inputs = map(Path, sys.argv[1:])
steps = (out / "steps.log").read_text().splitlines()
expected = {"PANEL_STATE": 8, "X11": 14, "DASHBOARD": 112, "PANEL": 4}
assert steps == ["BASELINE RC=1", "BASELINE_X11 RC=1"] + [name + " RC=0" for name in expected]

def passed(xml, count):
    rows = read(xml, Path.cwd())
    assert len(rows) == count and all(row["outcome"] == "passed" for row in rows.values()), xml
    return set(rows)

cases = {name: passed(out / (name + ".xml"), count) for name, count in expected.items()}
def names(keys):
    return {key.split("::")[-1] for key in keys}

new = {f"test_panel_state_reaches_second_subscription[{reply}-{method}]"
       for reply in ["live", "stale", "waiting", "mobile"] for method in ["keyboard", "mouse"]}
old = {f"test_subscription_input_reaches_second_catalog[{item}]" for item in ["live-keyboard", "live-mouse", "stale-keyboard", "stale-mouse", "unmeasured-keyboard", "unmeasured-mouse"]}
assert names(cases["PANEL_STATE"]) == new
assert names(cases["X11"]) == new | old
assert cases["PANEL_STATE"] <= cases["X11"]
assert cases["X11"] - cases["PANEL_STATE"] == {k for k in cases["DASHBOARD"] if k.split("::")[-1] in old}
assert len(cases["DASHBOARD"] | cases["PANEL"] | cases["PANEL_STATE"] | cases["X11"]) == 124
dashboard = cases["DASHBOARD"]

# Reference: compare every case by ID, including successful controls.
from xml.etree import ElementTree as ET
mouse = {key for key in new if key.endswith("-mouse]")}
assert len(mouse) == 4
for control, current in (("BASELINE", "PANEL_STATE"), ("BASELINE_X11", "X11")):
    xml = out / (control + ".xml")
    rows = read(xml, Path.cwd())
    assert rows.keys() == cases[current]
    failed = {key for key, row in rows.items() if row["outcome"] == "failure"}
    assert names(failed) == mouse and len(failed) == 4
    assert all(rows[key]["outcome"] == "passed" for key in rows.keys() - failed)
    errors = ET.parse(xml).findall(".//testcase/failure")
    assert len(errors) == 4
    for error in errors:
        body = "".join(error.itertext()) + " " + error.get("message", "")
        assert "sub:main" in body and "sub:primary" in body
        assert "index.data" in body and "UserRole" in body
    print(control, "EXPECTED_MISMATCH=4", "FIXED=4", "PRESERVED=", len(rows) - 4)

prior = inputs / "prior.xml"
if prior.is_file():
    assert dashboard == passed(prior, 112)
    print("PRIOR_XML=PASS 112/112")
else:
    print("PRIOR_XML=NOT_AVAILABLE")

print("CONTRACT=PASS UNIQUE=124 PANEL_STATE=8 X11=14")
PY
sha256sum "$out"/*.xml "$out"/*.log "$out"/*modules-*.sha256 "$out/archives.sha256"
~~~

**Условия приёмки.** Контрольные BASELINE и BASELINE_X11 на родителе обязаны вернуть по четыре отказа строго на сравнении UserRole первой строки до щелчка, остальные 4 и 10 сценариев должны пройти. Для кандидата в каждой из четырёх ситуаций проверьте мышь и клавишу ↓. В PANEL_STATE и X11 должны пройти одни и те же восемь проверок. Вторая фаза дополнительно содержит все шесть прежних сценариев из DASHBOARD. Сверьте 124 уникальных ключа и итог штатного contract-check. Если архив, импорт или сценарий расходится, укажите первую точку расхождения и точное наблюдение. Любой skip, дополнительный XML-кейс, отсутствие установки в префикс или неполный набор блокирует PASS.

1. Временный конфиг содержит три синтетические записи. Скрытая третья остаётся только в отдельном списке. Две действующие карточки идут в исходном порядке. Первая содержит 125 обычных серверов и 15 свежих ответов.
2. Проверьте полученный на стенде JSON до загрузки в Qt. Вторая карточка с одним сервером и свежим ответом должна сразу показать 1. При старом замере или ожидании она доступна с нулём ответов. Свежий замер добавляет одну строку без повторной активации. Переход в раздел подписок сохраняет выбор.
3. Для отдельной мобильной записи по умолчанию ожидаются ноль обычных серверов, один мобильный и пустая карта второй подписки. Проверьте отсутствие мобильного адреса среди обычных серверов. Запрещены восстановление скрытой записи, изменения настроек рабочего шлюза и разрешение мобильной группы.
5. В обоих вариантах Qt проверьте, что при переходе из панели первая строка имеет `sub:main`, а в прежней демонстрации — `sub:primary`. В обоих наборах цель — `sub:backup`. Нельзя переименовывать первую запись, вычислять эталон из самой модели или убирать проверку геометрии, клик, закрытие popup и единственное срабатывание индекса 1.
4. Зафиксируйте фактические результаты для обоих вариантов Qt, источники импортов, количество активаций и управляющих запросов. Допустимы только временные файлы VM. Фикстура панели запускается без слушателя. В фазе PANEL штатный тестовый сервер использует только loopback и тестовые данные VM.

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

Одним коммитом с `[skip ci]` опубликуйте `docs/reports/p1-subscription-click-ids-2026-12-30-148a9ce8.md` и одноимённый JSON в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, gui_sha256, control_tar_sha256, dashboard_py_sha256, delta_sha256, names_sha256, driver_sha256, pipeline_sha256, old_dashboard_sha256, old_pipeline_sha256, prior_report_sha=268e1fc0069840016bf36148d72808892d83c4f1, prior_report_md_sha256=a96f54ef9d71182288398ee8e6759defe1b33ec90e117dc9e6b608f83f7108e0, prior_report_json_sha256=a3390df9ab4ef9d068dacf0ac836ca8a468ee2e0b4b0cc453239066b9bf3c1d9. Укажите полные SHA-256 входов, образа, архива R4, sidecar, манифеста, модулей до и после, XML и журналов. Отдельно укажите PIN, TARGET_HEADS, INPUTS, IMAGE, PACKAGES, REPACK, PREFIX, IMPORTS, BASELINE, BASELINE_X11, PANEL_STATE, X11, DASHBOARD, PANEL, PRIOR_XML, CONTRACT, SHUTDOWN, OVERALL. Для отсутствующего прежнего XML допустим NOT_AVAILABLE. В случае ошибки запишите первую причину, точную фазу и идентификатор сценария. Сохраните локально XML и логи. На GitHub разрешены только обезличенные счётчики и хеши. Не публикуйте данные панели, файлы состояния, журналы, ссылки, имена подписок или пути хоста.

DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED. OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Приёмка архива требует отдельного согласования владельца для любого изменения на рабочем шлюзе.
