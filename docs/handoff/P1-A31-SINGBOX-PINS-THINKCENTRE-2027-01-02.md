# P1 · sing-box · Привязка SHA-256 к версии и архитектуре

**Flash · задание `p1-a31-singbox-pins-2027-01-02-5c093d72` · 2 января 2027 года.** Проверить подготовку A31-P1.3 в автономной VM. При выборе иной базовой версии родитель теряет закреплённые хеши 1.14.7. Кандидат хранит их под явным ключом версии и выбирает базовую пару из таблицы проверенных выпусков. Сверьте 1.14.7 и 1.14.9 для amd64 и arm64 с [инвентаризацией Go](https://github.com/1521572-lang/xgw/blob/65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f/docs/reports/2026-12-17T0030Z_p1-singbox-go-inventory.md) и [приёмкой аттестаций](https://github.com/1521572-lang/xgw/blob/9cde32f3980b75b3f9ec69232f3d65d6cfa72760/docs/reports/2026-12-16T2035Z_p1-singbox-reviewed-handoff.md). В отчёте о JVM [предыдущего задания](https://github.com/1521572-lang/xgw/blob/52ff1b9b537f4da8a38d4dd3489a8ab889094007/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md) таблица входов в MD не отобразилась. Для привязки используйте обе части отчёта, а для входов — JSON.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Используйте готовую Ubuntu 24.04 amd64 Qt под обычным пользователем, сеть выключена с подготовки, `-nic none`. Используйте только синтетические данные и локальные подмены. Без sudo, скачиваний, доустановки, сборок, CI, доступа к рабочему шлюзу и устройствам. Не запускайте реальные ядра, службы, GitHub CLI или обновления. Проверка 1.14.9 ограничена подменой константы в отдельном процессе Python до импорта модуля. При нарушении изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и выполните независимые фазы. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Кандидат | `5c093d72bb13ee4ec0e7fbf39b75bfc6ddac4ed6` |
| Родитель · Android JVM | `d0762d1cb6b209aec479836b2a49ddade05e1f2d` |
| Исходники Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Объединение A31 и R6 | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| A31 / R6 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| main / общая база / R2 | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` / `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/a31-singbox-pins-20270102` |
| Бандл SHA-256 | `e8eb7d1089d939b96d3ab4f434b46e9c9d0b0b5086f68526b0c1ce0305d2348a` |
| candidate.tar | `de5647ecd2f2a3afe353315f3fcc8ee3cd7752277b516979a7607aceaf5178c8` |
| parent.tar | `ebe2bdbbcb031a1599026833c3b8231854162ebc4d0a518eddca20c886c4ec5c` |
| files · 2 пути | `81c85a2c1f57046c61c51c76e588d8c050081e8aa098ff070a0120a733ef2d06` |
| sources.sha256 · 23 файла кандидата и 10 свидетельств | `432dee63ac537b4dfcd92a5b2afd5f1161684fdfeef1eda41fa09397ec889d72` |
| inputs.sha256 · 3 строки | `3e9f8bdb097827987bfb059d6842481028519ec7b648ffdb6634a9007db64c99` |
| ancestry.txt · 8 строк | `10984935ff77e5d9308ab581a49dbd4db6cb3225b9a07ea65582504185ab0861` |
| Поставка · родитель, 710 файлов | `143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd` |
| Поставка · кандидат, 710 файлов | `9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e` |
| Предыдущий отчёт / ТЗ | `52ff1b9b537f4da8a38d4dd3489a8ab889094007` / `584b0b7219d00ad32404a50ff070890231e6d4e7` |
| Инвентаризация Go / ТЗ | `65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f` / `fb2b88c19931f6e49a6d7e896b4a0a494c7ecfbd` |
| Проверка аттестаций / ТЗ | `9cde32f3980b75b3f9ec69232f3d65d6cfa72760` / `ab03a0c1f0346aa6b27f6a182d75133df7d20efc` |

## A. Привязка и входы

Запишите UTC начала. Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. В полной копии Git выполните команды в одной сессии Bash. Сверьте предыдущий отчёт MD/JSON, два отчёта sing-box, связанные задания и бандлы. Используйте только новое временное дерево.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=5c093d72bb13ee4ec0e7fbf39b75bfc6ddac4ed6
ref=refs/heads/codex/a31-singbox-pins-20270102
card=docs/handoff/P1-A31-SINGBOX-PINS-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-singbox-pins.bundle
parent=d0762d1cb6b209aec479836b2a49ddade05e1f2d
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
sub=58b3281389036fa42a25a8b5f7aa589df1578e8a
old=cf36f302f41e354e34f79e7bc19fec073bdd0abf
prev=52ff1b9b537f4da8a38d4dd3489a8ab889094007
prevTask=584b0b7219d00ad32404a50ff070890231e6d4e7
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
grep -Fq 'p1-a31-singbox-pins-2027-01-02-5c093d72' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = "6940677a970803ff632a83cefddb09c56be94566"
test "$(git rev-parse "$prev^^")" = "$prevTask"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$sub"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-android-config-20270102' \
    'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/subscription-visibility-no-links-20261231' refs/heads/main refs/heads/integration/proton-ui-20261211 \
    refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-android-config-20270102' \
    "$android" 'refs/heads/codex/a31-android-20261231' "$sub" 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
while IFS= read -r line; do grep -Fx "$line" "$pin/refs"; done <"$pin/expected"
git show "$task:$bundle" >"$pin/candidate.bundle"
printf '%s  %s\n' e8eb7d1089d939b96d3ab4f434b46e9c9d0b0b5086f68526b0c1ce0305d2348a "$pin/candidate.bundle" | sha256sum --strict -c -
git bundle verify "$pin/candidate.bundle"
test "$(git bundle list-heads "$pin/candidate.bundle")" = "$code $ref"
git fetch --no-tags "$pin/candidate.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" -eq 2
git diff --exit-code "$parent" "$code" -- android src/xgw/config.py README.md
test "$(git diff --name-only "$parent" "$code" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)" = src/xgw/sbcore/binary.py
git -c tar.umask=0002 archive --format=tar -o "$input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
for key in parent android merge orig base target sub old; do
    printf '%s %s %s\n' "$key" "${!key}" "$(git rev-list --left-right --count "${!key}...$code")"
done >"$pin/ancestry.txt"
printf '%s  %s\n' 10984935ff77e5d9308ab581a49dbd4db6cb3225b9a07ea65582504185ab0861 "$pin/ancestry.txt" | sha256sum --strict -c -
cat >"$input/sources.sha256" <<'SOURCES'
0c0105006a95db8d7e86f95da29271eb2b46cf9d845d825ba3c5453ea2469def  candidate/README.md
e5854a0e8f0491f1f341f0fdb8668641d13fc2b87eed8f35ec5f3e6b658d8357  candidate/docs/helpers/singbox_go_inventory.py
718a893fa13a67fd3692d9636db7ab7dda3043ab3d58f5a647671ba975c03606  candidate/docs/helpers/verify_singbox_attestation.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
1e945e6d88574c0a3e58f3cf5302c2619c6e891c0783b8ff9fa1ff7ae538ea65  candidate/src/xgw/apply/singbox_generation.py
dcc3a99f7feeb3d1d4dd645257967a2509082683542eb3caa95b842ba9303636  candidate/src/xgw/config.py
a1c8671be6ceb90c943b101a0426b33edb3826304221a7becc3a2003c45c4c7a  candidate/src/xgw/cores.py
56106d140d7de87a4654a10f9b043c0859fdfeeee8066742534d8d5c4ed0f30e  candidate/src/xgw/diag.py
75a9eaa82952c3945f30a00a70eca949dad4629412fe83bf6a5084069dcebd50  candidate/src/xgw/generator/singbox.py
1944543bdf99eb2af6a6cf396a60d7dbb3187c8796b84e8486ff64f29ef5378e  candidate/src/xgw/install.py
2366209a91821ddeeef9a0706a0e1673eeda129333143b92e1c9b69955801421  candidate/src/xgw/sbcore/binary.py
ffbf49ecd75ed27c3729e57932ad272e351144c423d72afc499c955c327f0c3e  candidate/src/xgw/sbcore/update.py
6a4de90f0d40bec52f24047b30cebef43120ab67a006f5d15b3d79a1e9d545b7  candidate/src/xgw/xraycore/binary.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
1ccbf2e32ccefee171ed2a043ac33dfe0d5dffdbac4a084ea2d752e99daeb995  candidate/tests/test_cores.py
ef14cdd1bf9ab7f375f5607bfaa57f0eb91922c8c5d63a28f2fd13e999d3e6b8  candidate/tests/test_diag.py
0ac41a57f3369ba06b2a596952c0ad495bc1c9e0ede19a77111e5096d02a2fbe  candidate/tests/test_install.py
b95e14932bd9dfecae25b0b14255d6f83b59911554b582dc912443b86f309db8  candidate/tests/test_singbox.py
83c62429c3349c0213e739efd83c16f5d6dc2fb01723a0b30753fadaa7616952  candidate/tests/test_singbox_attestation.py
3d492ba37f271b9c0108cd324c33a6fe2c6aacca0357ce0719235e461ad67727  candidate/tests/test_singbox_generation_helper.py
8a5f076bc3492ee4e85628a0ee8fdaad17ed75d9193bd8feacd234d779ff063f  candidate/tests/test_singbox_generation_stream.py
51930291ff0fc438315329b22d657aa3ef1284fd7f6acee29eddeabb52dfdc68  candidate/tests/test_singbox_generations.py
f77fd7048686daf4a0be49e645f4ded2dc1ba012c46628459104e25c9b971632  candidate/tests/test_singbox_go_inventory.py
45b05835a16aea657c45dc24292d9be62875b36ba8801b76db00db29994f7310  evidence/prev/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md
6d1ce2b61f0d6b9590c4f02ca0f936a4d83c24af1ef9989a2931ab44a12593ec  evidence/prev/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.json
cbfd845ab4aba1c99d9faeeb25f508a3f5b98efd61b9e343c7535b1761c3b9ca  evidence/prev/docs/handoff/P0-A31-ANDROID-CONFIG-THINKCENTRE-2027-01-02.md
f68fe2ac9b27a349757ae06564d77a340d10006ba51a6d081289e7cc6380e87c  evidence/prev/docs/handoff/artifacts/xgw-p0-a31-android-config.bundle
544482f3fa51080362e160b419648358db500578dc4ca3443c4f79973ea3b7c0  evidence/go/docs/reports/2026-12-17T0030Z_p1-singbox-go-inventory.md
354c5f12c302251acfe72bbd95ea243783cbbf585bba296c3b6fd50938ef58c2  evidence/go/docs/handoff/P1-SINGBOX-GO-INVENTORY-THINKCENTRE-2026-12-17.md
c10b8541be435228b65aee977833f0b105f03360ea45b9c0445743a059755ae1  evidence/go/docs/handoff/artifacts/xgw-p1-singbox-go-inventory.bundle
d8411734b441da418d261f80816159ab6e4a5ed29eb89e057d8aa676c7eeb52a  evidence/sb/docs/reports/2026-12-16T2035Z_p1-singbox-reviewed-handoff.md
951665ca365ae7fee9229ade499daadf1eeb584bb0c6c39dcd0e25958ddb6cfd  evidence/sb/docs/handoff/P1-SINGBOX-REVIEWED-HANDOFF-THINKCENTRE-2026-12-16.md
8ae53679918f0bfc22d69232bd9b25afc898b5abb1603963d46a8da67a0c28b5  evidence/sb/docs/handoff/artifacts/xgw-p1-singbox-reviewed-handoff.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
de5647ecd2f2a3afe353315f3fcc8ee3cd7752277b516979a7607aceaf5178c8  candidate.tar
ebe2bdbbcb031a1599026833c3b8231854162ebc4d0a518eddca20c886c4ec5c  parent.tar
81c85a2c1f57046c61c51c76e588d8c050081e8aa098ff070a0120a733ef2d06  files
INPUTS
printf '%s  %s\n' 432dee63ac537b4dfcd92a5b2afd5f1161684fdfeef1eda41fa09397ec889d72 "$input/sources.sha256" \
    3e9f8bdb097827987bfb059d6842481028519ec7b648ffdb6634a9007db64c99 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" -eq 33
test "$(wc -l <"$input/inputs.sha256")" -eq 3
while read -r hash file; do
    case "$file" in
        candidate/*) item="$code:${file#candidate/}" ;;
        evidence/prev/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md) item="$prev:docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md" ;;
        evidence/prev/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.json) item="$prev:docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.json" ;;
        evidence/prev/docs/handoff/P0-A31-ANDROID-CONFIG-THINKCENTRE-2027-01-02.md) item="$prevTask:docs/handoff/P0-A31-ANDROID-CONFIG-THINKCENTRE-2027-01-02.md" ;;
        evidence/prev/docs/handoff/artifacts/xgw-p0-a31-android-config.bundle) item="$prevTask:docs/handoff/artifacts/xgw-p0-a31-android-config.bundle" ;;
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
(cd "$input" && sha256sum --strict -c inputs.sha256)
test "$(find "$input" -maxdepth 1 -type f | wc -l)" -eq 5
~~~

Передайте только пять файлов из input на носителе только для чтения. Для двух архивов и метаданных достаточно 160 МБ. Сохраните ancestry.txt и сведения Git отдельно. Используйте отдельный носитель результатов.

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
pin=$(mktemp -d /var/tmp/xgw-singbox-pins.XXXXXXXX)
out="$pin/out"
mkdir -m 700 "$out" "$pin"/{home,tmp,runtime,root,candidate,parent}
test_py=${XGW_TEST_PY:-"$HOME/dns-env/bin/python"}
[[ "$test_py" = /* && -x "$test_py" ]]
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen
export PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_REGEN_GOLDEN XRAY_LOCATION_ASSET
unset XGW_R05_HOST_NETNS XGW_R05_TRANSITION_ROOT XGW_R05_XRAY_BIN XGW_R05_SINGBOX_BIN
unset XGW_R05_FLAT_XRAY_BIN
printf '%s  %s\n' 432dee63ac537b4dfcd92a5b2afd5f1161684fdfeef1eda41fa09397ec889d72 "$input/sources.sha256" \
    3e9f8bdb097827987bfb059d6842481028519ec7b648ffdb6634a9007db64c99 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 23 "$input/sources.sha256" | sha256sum --strict -c -) >"$out/source-check.log"
test "$(wc -l <"$out/source-check.log")" -eq 23
for tree in parent candidate; do
    (cd "$pin/$tree" && "$test_py" -I -B -) >"$out/$tree-payload.sha256" <<'PY'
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
done
printf '%s  %s\n' 143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd "$out/parent-payload.sha256" \
    9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e "$out/candidate-payload.sha256" | sha256sum --strict -c -
diff -u "$out/parent-payload.sha256" "$out/candidate-payload.sha256" >"$out/payload.diff" || test "$?" -eq 1
grep -Fxq -- '-e701376eafe1fa3d62d09084752d5e86029d1e3a2b5e50bb524ab7e51cf40b2e  src/xgw/sbcore/binary.py' "$out/payload.diff"
grep -Fxq -- '+2366209a91821ddeeef9a0706a0e1673eeda129333143b92e1c9b69955801421  src/xgw/sbcore/binary.py' "$out/payload.diff"
test "$(grep -Ec '^[+-][a-f0-9]{64}  ' "$out/payload.diff")" -eq 2
cd "$pin/candidate"
export PYTHONPATH=.:src:tests
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s\t%d\n' "$name" "$rc" >>"$out/phases"
    return "$rc"
}
~~~


Для обеих поставок ожидаются 209 файлов ядра, 431 файл интерфейса и 70 исходников zapret2. Единственное изменение в поставке — `src/xgw/sbcore/binary.py` с e701376eafe1fa3d62d09084752d5e86029d1e3a2b5e50bb524ab7e51cf40b2e на 2366209a91821ddeeef9a0706a0e1673eeda129333143b92e1c9b69955801421. Архивы Git нужны только для чтения исходников.

## C. Изолированная проверка выбора базовой версии

Проверьте отдельно исходный дефект и его устранение. Используйте новый процесс Python для каждого импорта, чтобы состояние не переносилось между сценариями. Измените константу только в памяти тестового процесса. В родителе ожидается потеря пары 1.14.7 при подмене на 1.14.9. Сверьте обе пары по исходной таблице и отчёту Go. В кандидате требуется корректная привязка всех четырёх хешей при обоих значениях базовой версии.

~~~bash
cat >"$pin/pins.py" <<'PY'
import sys
from xgw import config

mode = sys.argv[1]
assert config.SINGBOX_VERSION == "1.14.7"
assert "xgw.sbcore.binary" not in sys.modules
if mode != "default":
    config.SINGBOX_VERSION = "1.14.9"

from xgw.sbcore import binary

expected = {
    "1.14.7": {
        "x86_64": "f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a",
        "aarch64": "281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a",
    },
    "1.14.9": {
        "x86_64": "24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33",
        "aarch64": "4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505",
    },
}
assert binary.PINNED_VERSION == config.SINGBOX_VERSION
if mode == "parent":
    assert "1.14.7" not in binary.REVIEWED_SHA256
    assert binary.PINNED_SHA256 != binary.REVIEWED_SHA256["1.14.9"]
    for machine, digest in expected["1.14.7"].items():
        assert binary.PINNED_SHA256[("linux", machine)] == digest
    print("REPRO=PASS OLD_PINS_LOST=2 BASE_MISMATCH=2")
    raise SystemExit(0)

assert binary.PINNED_SHA256 is binary.REVIEWED_SHA256[config.SINGBOX_VERSION]
for version, machines in expected.items():
    for machine, digest in machines.items():
        platform = ("linux", machine)
        name = binary.asset_name(version, *platform)
        release = binary.Release("v" + version, {name: ("https://example.invalid", "")})
        assert binary.expected_sha256(release, name, *platform) == digest
        release.assets[name] = ("https://example.invalid", digest)
        assert binary.expected_sha256(release, name, *platform) == digest
        if version == config.SINGBOX_VERSION:
            assert binary.PINNED_SHA256[platform] == digest
        print(version, machine, digest)
print("PINS=PASS", "BASE=" + config.SINGBOX_VERSION, "CHECKED=4")
PY
(cd "$pin/parent" && phase REPRO "$test_py" -B -P "$pin/pins.py" parent) || :
phase DEFAULT "$test_py" -B -P "$pin/pins.py" default || :
phase ALTERNATE "$test_py" -B -P "$pin/pins.py" alternate || :
grep -Fxq 'SINGBOX_VERSION = "1.14.7"' src/xgw/config.py
cmp "$pin/parent/src/xgw/config.py" src/xgw/config.py
~~~

Проверьте отсутствие подмен в файлах и отсутствие сетевой активности. REPRO относится к моделированию будущей смены версии в родителе. Для DEFAULT нужен `BASE=1.14.7`, для ALTERNATE — `BASE=1.14.9`. В каждом случае выведите четыре хеша, сверенные как при наличии digest от API, так и при его отсутствии.

## D. Контракты и регрессия

Проверьте четыре новых сценария отдельно, затем полный набор без повторного подсчёта этих случаев. Используйте только `$test_py`. Включите тесты ядра, загрузки, аттестаций, инвентаризации, поколений, установки и диагностики. Исключите три группы, требующие реального Xray и systemd. Для остальных тестов обязательна изоляция. При отказе сохраните первый сбой и выполните независимые фазы.

~~~bash
run_tests() {
    local name=$1
    shift
    phase "$name" "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider \
        --tb=short -q --basetemp="$pin/pytest-$name" --junitxml="$out/$name.xml" "$@"
}
run_tests FOCUS tests/test_cores.py::test_reviewed_singbox_digest_is_bound_to_release_and_architecture || :
run_tests REGRESSION tests/test_cores.py tests/test_singbox.py tests/test_singbox_attestation.py \
    tests/test_singbox_go_inventory.py tests/test_singbox_generations.py \
    tests/test_singbox_generation_helper.py tests/test_singbox_generation_stream.py \
    tests/test_install.py::test_install_puts_sing_box_next_to_xray_with_its_own_service \
    tests/test_install.py::test_install_goes_on_when_sing_box_cannot_be_downloaded \
    tests/test_install.py::test_install_skips_sing_box_when_the_core_is_switched_off \
    tests/test_diag.py::test_singbox_states_in_diag \
    --deselect=tests/test_cores.py::test_boot_recovery_with_restricted_systemd_unit \
    --deselect=tests/test_cores.py::test_boot_recovers_xray_transition_with_restricted_systemd_unit \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary || :
if command -v ruff >/dev/null; then
    phase LINT ruff check --no-cache src/xgw/sbcore/binary.py tests/test_cores.py || :
fi
~~~

FOCUS требует 4/4. Для каждой архитектуры и версии проверьте отклонение хеша от другой версии и другой архитектуры. REGRESSION включает те же четыре случая. Укажите число уникальных тестов, ошибки и пропуски по модулям, отдельно подтвердите девять исключённых случаев. При недоступном Ruff отметьте LINT как BLOCKED отдельно. Для успешного результата блока обязательны FOCUS, REGRESSION и сверка текущей базы. Запуск реальных ядер и проверка живой смены поколений требуют отдельного окна.

## E. Завершение

Сохраните только обезличенные данные. Для каждой фазы запишите статус, фактический код возврата, счётчик и причину. Добавьте в `$out/summary` фактическое число случаев по модулям, итоги FOCUS и REGRESSION. Логи и JUnit храните локально. Не переносите в отчёт конфигурации, пользовательские пути, необработанные логи и XML.

~~~bash
deliver="$result/singbox-pins"
mkdir -m 700 "$deliver"
cp "$out/summary" "$out/phases" "$out/payload.diff" "$deliver/"
cp "$out/"{candidate,parent}-payload.sha256 "$deliver/"
(cd "$out" && find . -maxdepth 1 -type f \( -name '*.log' -o -name '*.xml' \) -print0 | \
    LC_ALL=C sort -z | xargs -0 -r sha256sum) >"$deliver/logs.sha256"
(cd "$deliver" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$deliver" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

Выключите VM, сверьте хеш образа, состояние диска и ведомости после переноса. Укажите UTC и причину любого отказа. PASS для этого блока требует совпадения привязок, 23/23 файлов, обеих ведомостей поставки, подтверждения REPRO, DEFAULT, ALTERNATE, FOCUS 4/4, регрессии без отказов и штатного завершения. FAIL для воспроизводимого дефекта. BLOCKED для недоступного обязательного инструмента. При нарушении целостности остановитесь. Если какого-либо выхода нет, укажите null, сохраните доступные результаты и сформируйте ведомость только для имеющихся файлов.

**Один отчёт.** Опубликуйте `docs/reports/p1-a31-singbox-pins-2027-01-02-5c093d72.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, android, merge, orig, sub, base, target, old, bundle_ref, bundle_sha256, previous_report, previous_task, go_report, go_task, sb_report, sb_task и SHA-256 отчётов, заданий и бандлов. Включите два пути, восемь строк ancestry и SHA-256 ancestry.txt, три входа и число строк ведомостей. В JSON укажите inputs.files, inputs.sources_sha256, inputs.inputs_sha256, changed_files, ancestry.content, ancestry.sha256, payload, pins, tests, phases, outcomes, criteria, artifact_hashes, shutdown. Приведите обе ведомости поставки с числом строк и SHA-256, точное изменение по `src/xgw/sbcore/binary.py`, четыре хеша для каждого значения базы, хеш каждого выхода, содержимое SHA256SUMS, logs.sha256 и SHA256SUMS.sha256. Укажите результаты PIN, SOURCES, INPUTS, PAYLOAD, REPRO, DEFAULT, ALTERNATE, FOCUS, REGRESSION, LINT, SHUTDOWN и OVERALL. Перед публикацией проверьте, что обе части отчёта содержат таблицу входов с фактическими хешами и размерами, а все поля согласованы.

Базовая версия в исходниках остаётся 1.14.7. Прежняя инвентаризация Go 1.26.11 для обеих версий и обеих архитектур относится к ранее проверенным архивам. Укажите `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Для смены базовой версии, живого окна и установки нужны отдельные решения владельца.
