# P1 · sing-box · Диапазоны версий Go и проверка профилей XGW

**Flash · задание `p1-a31-singbox-go-scope-2027-01-02-4ebbdae9` · 2 января 2027 года.** Проверить A31-P1.3 в автономной VM. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/fce6c7788dd0d94f4147ab9aa1fa2c0cecf6103e/docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.md) подтвердил хеши sing-box 1.14.7 и 1.14.9. Теперь сверьте шесть сообщений Go по версиям и проверьте, какие конфигурации создаёт XGW для основного процесса, следующего поколения и временной пробы. Для инвентаризации используйте только ранее проверенные локальные архивы. Диапазон версии и наличие настройки в синтетическом профиле не доказывают достижимость конкретного вызова на шлюзе.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Используйте готовую Ubuntu 24.04 amd64 Qt под обычным пользователем, сеть выключена с подготовки, `-nic none`. Используйте только синтетические данные и локальные подмены. Без sudo, скачиваний, доустановки, сборок, CI, доступа к рабочему шлюзу и устройствам. Не запускайте реальные ядра, службы, GitHub CLI или обновления. Проверка ELF ограничена чтением метаданных через проверенный Go. При нарушении изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и выполните независимые фазы. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Кандидат | `4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f` |
| Родитель · проверка хешей | `5c093d72bb13ee4ec0e7fbf39b75bfc6ddac4ed6` |
| Исходники Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Объединение A31 и R6 | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| A31 / R6 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| main / общая база / R2 | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` / `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/a31-singbox-go-scope-20270102` |
| Бандл SHA-256 | `51ae9c41a3e47e6afdc4f6ae97675dd041199221c3c0bc25d49b39975c41267f` |
| candidate.tar | `5b5f24a61bac87e3fbeda440ad139babf1b7ff45c6a350a2a1297c5e20c826a7` |
| files · 2 пути | `1611c6dbd64c36ad169a592c0455e90ff39da215f59dda304127247f5f41d103` |
| sources.sha256 · 31 файл кандидата и 10 свидетельств | `f78d131bfa7173b64ec3d9fd75b876a17bac9f9858f03b1ab01d4853d0378b14` |
| inputs.sha256 · 7 строк с учётом отсутствующих входов | `1fbaef836b52dcb0ac6dd7d27b0ef2bfea9f61cdeda898d0924b74be2d919ab2` |
| ancestry.txt · 8 строк | `575e5a8d87c284f7f819588bc65f7e996232414bfa2115ac3b3ae51bcc595d87` |
| Поставка · 710 файлов | `9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e` |
| Предыдущий отчёт / ТЗ | `fce6c7788dd0d94f4147ab9aa1fa2c0cecf6103e` / `aceeb6f62ea803640548d51adca894d990e254d5` |
| Инвентаризация Go / ТЗ | `65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f` / `fb2b88c19931f6e49a6d7e896b4a0a494c7ecfbd` |
| Проверка аттестаций / ТЗ | `9cde32f3980b75b3f9ec69232f3d65d6cfa72760` / `ab03a0c1f0346aa6b27f6a182d75133df7d20efc` |

## A. Привязка и входы

Запишите UTC начала. Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. В полной копии Git выполните команды в одной сессии Bash. Сверьте предыдущий отчёт MD/JSON, два отчёта sing-box, связанные задания и бандлы. Используйте только новое временное дерево.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f
ref=refs/heads/codex/a31-singbox-go-scope-20270102
card=docs/handoff/P1-A31-SINGBOX-GO-SCOPE-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-singbox-go-scope.bundle
parent=5c093d72bb13ee4ec0e7fbf39b75bfc6ddac4ed6
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
sub=58b3281389036fa42a25a8b5f7aa589df1578e8a
old=cf36f302f41e354e34f79e7bc19fec073bdd0abf
prev=fce6c7788dd0d94f4147ab9aa1fa2c0cecf6103e
prevTask=aceeb6f62ea803640548d51adca894d990e254d5
goReport=65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f
goTask=fb2b88c19931f6e49a6d7e896b4a0a494c7ecfbd
sbReport=9cde32f3980b75b3f9ec69232f3d65d6cfa72760
sbTask=ab03a0c1f0346aa6b27f6a182d75133df7d20efc
pin=$(mktemp -d /var/tmp/xgw-android.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$ref" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-singbox-go-scope-2027-01-02-4ebbdae9' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = "13c7cd03038a70c712441669a461afb47e1443cf"
test "$(git rev-parse "$prev^^")" = "$prevTask"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$sub"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-singbox-pins-20270102' \
    'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/subscription-visibility-no-links-20261231' refs/heads/main refs/heads/integration/proton-ui-20261211 \
    refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-singbox-pins-20270102' \
    "$android" 'refs/heads/codex/a31-android-20261231' "$sub" 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
while IFS= read -r line; do grep -Fx "$line" "$pin/refs"; done <"$pin/expected"
git show "$task:$bundle" >"$pin/candidate.bundle"
printf '%s  %s\n' 51ae9c41a3e47e6afdc4f6ae97675dd041199221c3c0bc25d49b39975c41267f "$pin/candidate.bundle" | sha256sum --strict -c -
git bundle verify "$pin/candidate.bundle"
test "$(git bundle list-heads "$pin/candidate.bundle")" = "$code $ref"
git fetch --no-tags "$pin/candidate.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" -eq 2
git diff --exit-code "$parent" "$code" -- android README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
for key in parent android merge orig base target sub old; do
    printf '%s %s %s\n' "$key" "${!key}" "$(git rev-list --left-right --count "${!key}...$code")"
done >"$pin/ancestry.txt"
printf '%s  %s\n' 575e5a8d87c284f7f819588bc65f7e996232414bfa2115ac3b3ae51bcc595d87 "$pin/ancestry.txt" | sha256sum --strict -c -
cat >"$input/sources.sha256" <<'SOURCES'
0c0105006a95db8d7e86f95da29271eb2b46cf9d845d825ba3c5453ea2469def  candidate/README.md
5457d96af18387ebb56e31433570cbdbd1880a9d76fe67dfc126f3bc66d76eb0  candidate/docs/helpers/singbox_go_inventory.py
718a893fa13a67fd3692d9636db7ab7dda3043ab3d58f5a647671ba975c03606  candidate/docs/helpers/verify_singbox_attestation.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
96014d3785e35266c361efde296b363211d6bc022f297de0c01f69644ea37f0c  candidate/src/xgw/apply/singbox.py
1e945e6d88574c0a3e58f3cf5302c2619c6e891c0783b8ff9fa1ff7ae538ea65  candidate/src/xgw/apply/singbox_generation.py
60800d58c292a5722a860bc221fdf5b52ee00361c3c957d1b3e947e02fde8536  candidate/src/xgw/apply/singbox_probe.py
35ec6ecf31725b6fc27a7a5c05f0404e05dfa26659d4e9409fa2cd1cccda9d3f  candidate/src/xgw/apply/singbox_process.py
dcc3a99f7feeb3d1d4dd645257967a2509082683542eb3caa95b842ba9303636  candidate/src/xgw/config.py
a1c8671be6ceb90c943b101a0426b33edb3826304221a7becc3a2003c45c4c7a  candidate/src/xgw/cores.py
56106d140d7de87a4654a10f9b043c0859fdfeeee8066742534d8d5c4ed0f30e  candidate/src/xgw/diag.py
9ac7759b768a9a7cbebbaeef712539f4879ad2f03523ece3c80c9eed50aaa52e  candidate/src/xgw/freepool/probe.py
f6947ec26807d566798dc9b1b7aaea102a76ca6fe4da3d20c6f74cb22084d4a5  candidate/src/xgw/freepool/providers.py
75a9eaa82952c3945f30a00a70eca949dad4629412fe83bf6a5084069dcebd50  candidate/src/xgw/generator/singbox.py
1944543bdf99eb2af6a6cf396a60d7dbb3187c8796b84e8486ff64f29ef5378e  candidate/src/xgw/install.py
2366209a91821ddeeef9a0706a0e1673eeda129333143b92e1c9b69955801421  candidate/src/xgw/sbcore/binary.py
ffbf49ecd75ed27c3729e57932ad272e351144c423d72afc499c955c327f0c3e  candidate/src/xgw/sbcore/update.py
603bb49046d7093dd8424c962ac1c2f35a5cbbd3986e0179df16b378666ade22  candidate/src/xgw/watch/shadow.py
6a4de90f0d40bec52f24047b30cebef43120ab67a006f5d15b3d79a1e9d545b7  candidate/src/xgw/xraycore/binary.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
57d5fd064c99696ea11281a973c26b5ef11adb9b3b1bcb8d3a2dcf53576b84b1  candidate/tests/links.py
1ccbf2e32ccefee171ed2a043ac33dfe0d5dffdbac4a084ea2d752e99daeb995  candidate/tests/test_cores.py
ef14cdd1bf9ab7f375f5607bfaa57f0eb91922c8c5d63a28f2fd13e999d3e6b8  candidate/tests/test_diag.py
64a619c6a2b33eafb42cbe7accfcc86ce0f63ebb8a44bdeb5060480b7db2a7fe  candidate/tests/test_freepool.py
0ac41a57f3369ba06b2a596952c0ad495bc1c9e0ede19a77111e5096d02a2fbe  candidate/tests/test_install.py
b95e14932bd9dfecae25b0b14255d6f83b59911554b582dc912443b86f309db8  candidate/tests/test_singbox.py
83c62429c3349c0213e739efd83c16f5d6dc2fb01723a0b30753fadaa7616952  candidate/tests/test_singbox_attestation.py
3d492ba37f271b9c0108cd324c33a6fe2c6aacca0357ce0719235e461ad67727  candidate/tests/test_singbox_generation_helper.py
8a5f076bc3492ee4e85628a0ee8fdaad17ed75d9193bd8feacd234d779ff063f  candidate/tests/test_singbox_generation_stream.py
51930291ff0fc438315329b22d657aa3ef1284fd7f6acee29eddeabb52dfdc68  candidate/tests/test_singbox_generations.py
485f181da0b2287f4da962fe555681f9a387d308f3ef91bc12d3e6d7053f309b  candidate/tests/test_singbox_go_inventory.py
1d3e6b57c2ea50c2aa7723dfb0c1483c0186247dd0a5fb82768a1ad1bcdb255f  evidence/prev/docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.md
143836e42d9d77e615f07e05f333a7e4bed820b1fea33a61f4b9eab5975537a9  evidence/prev/docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.json
a4fcad7b141e0a64e47cabac5feb874af1d13e8840209efa2dd8809e7edb3bc7  evidence/prev/docs/handoff/P1-A31-SINGBOX-PINS-THINKCENTRE-2027-01-02.md
e8eb7d1089d939b96d3ab4f434b46e9c9d0b0b5086f68526b0c1ce0305d2348a  evidence/prev/docs/handoff/artifacts/xgw-p1-a31-singbox-pins.bundle
544482f3fa51080362e160b419648358db500578dc4ca3443c4f79973ea3b7c0  evidence/go/docs/reports/2026-12-17T0030Z_p1-singbox-go-inventory.md
354c5f12c302251acfe72bbd95ea243783cbbf585bba296c3b6fd50938ef58c2  evidence/go/docs/handoff/P1-SINGBOX-GO-INVENTORY-THINKCENTRE-2026-12-17.md
c10b8541be435228b65aee977833f0b105f03360ea45b9c0445743a059755ae1  evidence/go/docs/handoff/artifacts/xgw-p1-singbox-go-inventory.bundle
d8411734b441da418d261f80816159ab6e4a5ed29eb89e057d8aa676c7eeb52a  evidence/sb/docs/reports/2026-12-16T2035Z_p1-singbox-reviewed-handoff.md
951665ca365ae7fee9229ade499daadf1eeb584bb0c6c39dcd0e25958ddb6cfd  evidence/sb/docs/handoff/P1-SINGBOX-REVIEWED-HANDOFF-THINKCENTRE-2026-12-16.md
8ae53679918f0bfc22d69232bd9b25afc898b5abb1603963d46a8da67a0c28b5  evidence/sb/docs/handoff/artifacts/xgw-p1-singbox-reviewed-handoff.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
5b5f24a61bac87e3fbeda440ad139babf1b7ff45c6a350a2a1297c5e20c826a7  candidate.tar
1611c6dbd64c36ad169a592c0455e90ff39da215f59dda304127247f5f41d103  files
625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f  go1.26.12.linux-amd64.tar.gz
f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a  sing-box-1.14.7-linux-amd64.tar.gz
281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a  sing-box-1.14.7-linux-arm64.tar.gz
24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33  sing-box-1.14.9-linux-amd64.tar.gz
4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505  sing-box-1.14.9-linux-arm64.tar.gz
INPUTS
printf '%s  %s\n' f78d131bfa7173b64ec3d9fd75b876a17bac9f9858f03b1ab01d4853d0378b14 "$input/sources.sha256" \
    1fbaef836b52dcb0ac6dd7d27b0ef2bfea9f61cdeda898d0924b74be2d919ab2 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" -eq 41
test "$(wc -l <"$input/inputs.sha256")" -eq 7
while read -r hash file; do
    case "$file" in
        candidate/*) item="$code:${file#candidate/}" ;;
        evidence/prev/docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.md) item="$prev:docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.md" ;;
        evidence/prev/docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.json) item="$prev:docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.json" ;;
        evidence/prev/docs/handoff/P1-A31-SINGBOX-PINS-THINKCENTRE-2027-01-02.md) item="$prevTask:docs/handoff/P1-A31-SINGBOX-PINS-THINKCENTRE-2027-01-02.md" ;;
        evidence/prev/docs/handoff/artifacts/xgw-p1-a31-singbox-pins.bundle) item="$prevTask:docs/handoff/artifacts/xgw-p1-a31-singbox-pins.bundle" ;;
        evidence/go/docs/reports/2026-12-17T0030Z_p1-singbox-go-inventory.md) item="$goReport:docs/reports/2026-12-17T0030Z_p1-singbox-go-inventory.md" ;;
        evidence/go/docs/handoff/P1-SINGBOX-GO-INVENTORY-THINKCENTRE-2026-12-17.md) item="$goTask:docs/handoff/P1-SINGBOX-GO-INVENTORY-THINKCENTRE-2026-12-17.md" ;;
        evidence/go/docs/handoff/artifacts/xgw-p1-singbox-go-inventory.bundle) item="$goTask:docs/handoff/artifacts/xgw-p1-singbox-go-inventory.bundle" ;;
        evidence/sb/docs/reports/2026-12-16T2035Z_p1-singbox-reviewed-handoff.md) item="$sbReport:docs/reports/2026-12-16T2035Z_p1-singbox-reviewed-handoff.md" ;;
        evidence/sb/docs/handoff/P1-SINGBOX-REVIEWED-HANDOFF-THINKCENTRE-2026-12-16.md) item="$sbTask:docs/handoff/P1-SINGBOX-REVIEWED-HANDOFF-THINKCENTRE-2026-12-16.md" ;;
        evidence/sb/docs/handoff/artifacts/xgw-p1-singbox-reviewed-handoff.bundle) item="$sbTask:docs/handoff/artifacts/xgw-p1-singbox-reviewed-handoff.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
(cd "$input" && head -n 2 inputs.sha256 | sha256sum --strict -c -)
while read -r hash file; do
    case "$file" in
        candidate.tar|files) continue ;;
    esac
    root=${XGW_GO_INPUTS:-}
    if [[ -z "$root" ]]; then continue; fi
    [[ "$root" = /* && -d "$root" ]]
    if [[ ! -e "$root/$file" && ! -L "$root/$file" ]]; then continue; fi
    [[ -f "$root/$file" && ! -L "$root/$file" ]]
    printf '%s  %s\n' "$hash" "$root/$file" | sha256sum --strict -c -
    cp -- "$root/$file" "$input/$file"
    printf '%s  %s\n' "$hash" "$input/$file" | sha256sum --strict -c -
done <"$input/inputs.sha256"
~~~

Укажите XGW_GO_INPUTS как абсолютный путь к локальному каталогу ранее проверенных архивов по [отчёту Go](https://github.com/1521572-lang/xgw/blob/65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f/docs/reports/2026-12-17T0030Z_p1-singbox-go-inventory.md). При отсутствии каталога или части входов сохраните полную ведомость и передайте только доступные файлы. Носитель input только для чтения. Размер образа рассчитывайте по объёму файлов с запасом на метаданные. Сохраните ancestry.txt и сведения Git отдельно. Используйте отдельный носитель результатов.

## B. Образ и контроль поставки

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR на отдельные носители. Используйте одну сессию Bash внутри гостя. Путь XGW_TEST_PY указывает на готовый Python с pytest. Сохраняйте его как путь к исполняемому файлу в окружении. Для сравнения поставки вычислите SHA по спискам файлов из каждого дерева. Запишите версии, SHA образа до запуска и режимы монтирования.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]]
input=$(realpath -e "${XGW_INPUT_DIR:?}")
result=$(realpath -e "${XGW_RESULT_DIR:?}")
test "$(findmnt -no OPTIONS -T "$input" | tr , '\n' | grep -Fx ro)" = ro
test "$(findmnt -no SOURCE -T "$input")" != "$(findmnt -no SOURCE -T "$result")"
test "$(ls /sys/class/net)" = lo
test "$(find "$result" -mindepth 1 -maxdepth 1 ! -name lost+found -print -quit)" = ""
pin=$(mktemp -d /var/tmp/xgw-go-scope.XXXXXXXX)
out="$pin/out"
mkdir -m 700 "$out" "$pin"/{home,tmp,runtime,root,candidate}
test_py=${XGW_TEST_PY:-"$HOME/dns-env/bin/python"}
[[ "$test_py" = /* && -x "$test_py" ]]
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen
export PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_REGEN_GOLDEN XRAY_LOCATION_ASSET
unset XGW_R05_HOST_NETNS XGW_R05_TRANSITION_ROOT XGW_R05_XRAY_BIN XGW_R05_SINGBOX_BIN
unset XGW_R05_FLAT_XRAY_BIN
printf '%s  %s\n' f78d131bfa7173b64ec3d9fd75b876a17bac9f9858f03b1ab01d4853d0378b14 "$input/sources.sha256" \
    1fbaef836b52dcb0ac6dd7d27b0ef2bfea9f61cdeda898d0924b74be2d919ab2 "$input/inputs.sha256" | sha256sum --strict -c -
while read -r hash file; do
    if [[ ! -e "$input/$file" && ! -L "$input/$file" ]]; then
        printf 'MISSING %s\n' "$file" >>"$out/inputs.log"
        continue
    fi
    [[ -f "$input/$file" && ! -L "$input/$file" ]]
    (cd "$input" && printf '%s  %s\n' "$hash" "$file" | sha256sum --strict -c -) >>"$out/inputs.log"
done <"$input/inputs.sha256"
test -f "$input/candidate.tar" && test -f "$input/files"
tar -xf "$input/candidate.tar" -C "$pin/candidate"
(cd "$pin" && head -n 31 "$input/sources.sha256" | sha256sum --strict -c -) >"$out/source-check.log"
test "$(wc -l <"$out/source-check.log")" -eq 31
cd "$pin/candidate"
"$test_py" -I -B - >"$out/payload.sha256" <<'PY'
import hashlib
import json
from pathlib import Path

core = Path("packaging/release-files.txt").read_text().splitlines()
gui = Path("src/xgw/gui/proton-files.txt").read_text().splitlines()
upstream = json.loads(Path("third_party/zapret2/UPSTREAM.json").read_text())["files"]
assert (len(core), len(gui), len(upstream)) == (209, 431, 70)
paths = core + ["vpn_ui/" + p for p in gui] + ["third_party/zapret2/" + p for p in upstream]
assert len(paths) == len(set(paths)) == 710
for path in sorted(paths):
    file = Path(path)
    assert file.is_file() and file.resolve() == Path.cwd() / file
    print(hashlib.sha256(file.read_bytes()).hexdigest(), path, sep="  ")
PY
printf '%s  %s\n' 9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e "$out/payload.sha256" | sha256sum --strict -c -
export PYTHONPATH=.:src:tests
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s\t%d\n' "$name" "$rc" >>"$out/phases"
    return "$rc"
}
~~~

В поставке ожидаются 209 файлов ядра, 431 файл интерфейса и 70 исходников zapret2. Хеш ведомости совпадает с родителем. Убедитесь, что никаких изменений в поставке нет.

## C. Диапазоны и локальные конфигурации

Сверьте [бюллетень Go от 8 декабря 2026 года](https://groups.google.com/g/golang-announce/c/m-SiZ8ZdQyI/m/aUSQXs10AQAJ) по таблице ниже. Ссылки для проверки исходных сведений. В VM работайте по таблице без сети.

| Запись | Условие для оценки | Go 1.26.11 |
|---|---|---|
| [GO-2026-7037](https://pkg.go.dev/vuln/GO-2026-7037) | Разбор форм, MIME и обратный HTTP-прокси | in_range |
| [GO-2026-7038](https://pkg.go.dev/vuln/GO-2026-7038) | Обработка ошибок JSON в ветке Go 1.27 | outside_range |
| [GO-2026-7039](https://pkg.go.dev/vuln/GO-2026-7039) | Обработка имён полей multipart | in_range |
| [GO-2026-7049](https://pkg.go.dev/vuln/GO-2026-7049) | HTTP-клиент с HTTPS-прокси | in_range |
| [GO-2026-7051](https://pkg.go.dev/vuln/GO-2026-7051) | Преобразование имён IDNA в HTTP | in_range |
| [GO-2026-7052](https://pkg.go.dev/vuln/GO-2026-7052) | Обратный прокси и заголовки после тела ответа | in_range |

Выполните 23 проверки инвентаризации, включая 8 новых. При отсутствии архивов эти проверки доступны с подменами. Проверьте конфигурации в памяти. Не публикуйте сами конфиги, адреса серверов, пароли или секреты.

~~~bash
run_tests() {
    local name=$1
    shift
    phase "$name" "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider \
        --tb=short -q --basetemp="$pin/pytest-$name" --junitxml="$out/$name.xml" "$@"
}
run_tests INVENTORY tests/test_singbox_go_inventory.py || :
run_tests PROFILES tests/test_singbox.py::test_config_has_a_bridge_per_variant_and_nothing_else \
    tests/test_singbox.py::test_ports_password_and_secret_survive_a_rebuild \
    tests/test_singbox_generations.py::test_prepare_api_switch_drain_and_next_generation \
    tests/test_freepool.py::test_singbox_probe_config_mirrors_the_bridge || :
run_tests PINS tests/test_singbox_attestation.py \
    tests/test_cores.py::test_reviewed_singbox_digest_is_bound_to_release_and_architecture || :
if command -v ruff >/dev/null; then
    phase LINT ruff check --no-cache docs/helpers/singbox_go_inventory.py \
        tests/test_singbox_go_inventory.py || :
fi
cat >"$pin/profiles.py" <<'PY'
import json
from test_freepool import _list_pages
from test_singbox import _nodes, HY2, ANYTLS
from xgw.config import Config
from xgw.apply import singbox_generation
from xgw.generator import singbox
from xgw.freepool import probe, providers
from xgw.freepool.models import Backend

cfg = Config()
plan = singbox.build(cfg, _nodes(HY2, ANYTLS), {})
assert plan is not None
main = plan.config
next_config, _ = singbox_generation.remap(cfg, main, {"outbounds": []}, main)
for name, data, kind in (("MAIN", main, "socks"), ("NEXT", next_config, "mixed")):
    clash = data["experimental"]["clash_api"]
    assert clash["external_controller"].split(":")[0] == "127.0.0.1"
    assert clash["secret"]
    assert data["inbounds"] and all(
        item["listen"] == "127.0.0.1" and item["type"] == kind and item["users"][0]["password"]
        for item in data["inbounds"]
    )
    print(name, "LOOPBACK=YES", "CLASH=YES", "SECRET=YES", "INBOUND=" + kind)
assert main["experimental"]["clash_api"]["external_controller"] != (
    next_config["experimental"]["clash_api"]["external_controller"]
)
documents = [(url, _list_pages()[url][1]) for url in providers.LIST_URLS[providers.IGARECK]]
variants = providers.parse_link_list(providers.IGARECK, documents, now=1.0).variants
[hy2] = [item for item in variants if item.backend == Backend.SINGBOX]
temporary = probe.singbox_config(hy2, cfg, 18080, "p" * 16, {})
assert "experimental" not in temporary
[inbound] = temporary["inbounds"]
assert inbound["listen"] == "127.0.0.1" and inbound["type"] == "http"
assert inbound["users"][0]["password"]
print("PROBE LOOPBACK=YES CLASH=NO SECRET=YES INBOUND=http")
for name, data in (("MAIN", main), ("NEXT", next_config), ("PROBE", temporary)):
    keys = ("external_ui", "external_ui_download_url", "reverse_proxy")
    assert not any(key in json.dumps(data) for key in keys)
    print(name, "EXPLICIT_UI_OR_REVERSE_PROXY=NO")
PY
phase PROFILE_SHAPE "$test_py" -B -P "$pin/profiles.py" || :
~~~

INVENTORY 23/23, PROFILES 4/4, PINS 16/16. Проверьте отдельно шесть диапазонов и два вызова CLI с флагом и без него. Для Go 1.26.11 ожидаются пять записей in_range, для 1.27.4 шесть, для 1.26.12 и 1.27.5 ни одной. Для неподдерживаемой ветки и предварительного выпуска ожидается unknown. Для MAIN и NEXT проверьте локальный Clash API с секретом и разные порты. Для PROBE подтвердите HTTP-вход с паролем и отсутствие Clash API. Отсутствие настройки в конфигурации не устанавливает отсутствие кода в бинарнике. LINT при отсутствии Ruff отметьте отдельно.

## D. Инвентаризация архивов

Используйте только сверенный Go из предыдущей приёмки. Не запускайте исполняемые файлы sing-box. При отсутствии архива зафиксируйте BLOCKED для соответствующей проверки. Для отсутствующего Go отметьте BLOCKED для чтения метаданных всех четырёх архивов.

~~~bash
export GOENV=off GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOFLAGS=''
if [[ -f "$input/go1.26.12.linux-amd64.tar.gz" ]]; then
    tar -xf "$input/go1.26.12.linux-amd64.tar.gz" -C "$pin"
    go="$pin/go/bin/go"
    phase GO_TOOL "$go" version
    grep -Fxq 'go version go1.26.12 linux/amd64' "$out/GO_TOOL.log"
    for version in 1.14.7 1.14.9; do
        for arch in amd64 arm64; do
            archive="$input/sing-box-$version-linux-$arch.tar.gz"
            if [[ ! -f "$archive" ]]; then continue; fi
            phase "META-$version-$arch" "$test_py" -B -P -m docs.helpers.singbox_go_inventory \
                --go "$go" "$version" "$arch" "$archive" --december-scope || :
        done
    done
fi
~~~

Для каждой пары запишите SHA-256, версию Go, commit, архитектуру, `december_bulletin_status` и шесть значений `december_advisories`. Сверьте commit 1.14.7 с `36c518d82febfc36a2ce65ab5557ab14948e9afa`, 1.14.9 с `45705f2fd5aaece9b64ee55802b5ec04e658c6a0`. Для всех четырёх архивов ожидается go1.26.11. Сверьте результаты с [историей выпусков Go](https://go.dev/doc/devel/release#go1.26.12) и инвентаризацией. Не запускайте ядра, запросы и проверки на уязвимость.

## E. Завершение

Сохраните только обезличенные данные. Для каждой фазы запишите статус, фактический код возврата, счётчик и причину. Добавьте в `$out/summary` фактическое число случаев по модулям, итоги проверок профилей и метаданных. Логи и JUnit храните локально.

~~~bash
deliver="$result/go-scope"
mkdir -m 700 "$deliver"
cp "$out/summary" "$out/phases" "$out/payload.sha256" "$deliver/"
(cd "$out" && find . -maxdepth 1 -type f \( -name '*.log' -o -name '*.xml' \) -print0 | \
    LC_ALL=C sort -z | xargs -0 -r sha256sum) >"$deliver/logs.sha256"
(cd "$deliver" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$deliver" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

Выключите VM, сверьте хеш образа, состояние диска и ведомости после переноса. Укажите UTC и причину любого отказа. PASS для этого блока требует совпадения привязок, 31/31 файлов, 710 файлов поставки, 43 уникальных тестов, PROFILE_SHAPE, четырёх проверенных архивов и штатного завершения. FAIL для воспроизводимого дефекта. BLOCKED для недоступного обязательного входа. Укажите отдельно статус LINT. При нарушении целостности остановитесь. Если какого-либо выхода нет, укажите null, сохраните доступные результаты и сформируйте ведомость только для имеющихся файлов.

**Один отчёт.** Опубликуйте `docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, android, merge, orig, sub, base, target, old, bundle_ref, bundle_sha256, previous_report, previous_task, go_report, go_task, sb_report, sb_task и SHA-256 отчётов, заданий и бандлов. Включите два пути, восемь строк ancestry и SHA-256 ancestry.txt, семь входов и число строк ведомостей. В JSON укажите inputs.files, inputs.sources_sha256, inputs.inputs_sha256, changed_files, ancestry.content, ancestry.sha256, payload, profiles, metadata, tests, phases, outcomes, criteria, artifact_hashes, shutdown. Приведите SHA-256 ведомости поставки, каждый выход, содержимое SHA256SUMS, logs.sha256 и SHA256SUMS.sha256. Укажите PIN, SOURCES, INPUTS, PAYLOAD, INVENTORY, PROFILES, PROFILE_SHAPE, PINS, GO_TOOL, четыре META, LINT, SHUTDOWN и OVERALL. Перед публикацией проверьте, что в Markdown отображены семь строк таблицы входов с фактическими хешами и размерами. При отсутствии входа укажите null. Сверьте таблицу с JSON.

В выводе различайте диапазон версии, настройки синтетических профилей и сведения о рабочем шлюзе. Для каждой из шести записей укажите, какие подтверждения есть и какие факты остались неизвестными. Не объявляйте смену базовой версии исправлением бюллетеня. Укажите `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Для смены базовой версии, живого окна и установки нужны отдельные решения владельца.
