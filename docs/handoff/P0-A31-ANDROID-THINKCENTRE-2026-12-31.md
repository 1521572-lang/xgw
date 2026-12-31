# P0 · Проверка Android 0.2.0 в автономной VM

**Flash · задание `p0-a31-android-2026-12-31-7e48111c`.** Проверьте вторую волну [плана](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/plans/MECHANISMS-2026-12-31.md). A31-P0.6 охватывает проверку конфига, остановку службы и локальную панель. Для Android в A31-P1.3 нужны версия, контроль дистрибутива и допуск обновления. Закройте отдельно LINT первой волны на родителе. [Прошлый отчёт](https://github.com/1521572-lang/xgw/blob/9bb673288219f0464cc28e215b34b922f234cd67/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.md) уже принят по шести функциональным критериям.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Сеть гостя выключена с подготовки. На хосте исключены запуск кода, сборки, установка, sudo, инструменты Android и обращения к шлюзу. В госте только обычный пользователь, локальные ресурсы и временные тестовые ключи. Без скачиваний, доустановки, CI, доступа к устройствам, подключения VPN и публикации APK. Не меняйте подготовленный образ, код, пороги и настройки защиты. Выполняйте доступные независимые фазы при нехватке инструментов. При нарушении изоляции или несовпадении SHA остановитесь. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Родитель · Волна 1 | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| Основа · main | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| До аудита · integration | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ref | `refs/heads/codex/a31-android-20261231` |
| SHA-256 бандла | `34151bccdd8ef272c97417930eab13881dab2067c0598831040467618c257fdd` |
| SHA-256 candidate.tar | `f75d81cce535234c642aad53ba479189a6891120d7828eee4b6fc4d54e128daf` |
| SHA-256 parent.tar | `ca6e77ae0cdda744b02b2635515ad951f7713413ab73740d1d8a63781f5473d3` |
| SHA-256 files · 15 путей | `a9abbaf716bbc80066ce25ef20a9140ece93467360cc231e7e3045e0395b4d4a` |
| SHA-256 sources.sha256 · 68 строк | `eb6e90e8566a1b1fead82df6ff951a842f9cd7e33599f026e9dfcd5ab3e1dc55` |
| SHA-256 inputs.sha256 · 6 строк | `53bfc8d95c2600a12df607dfd0296a497535fae17c782c3dd6a1684df6681b8b` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=7e48111c6db91672cbf7bc45e98efbfb5cf418af
parent=c0c2a53cc964197d3ad1db2bad1719ec3de3b640
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/a31-android-20261231
card=docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p0-a31-android.bundle
previous=9bb673288219f0464cc28e215b34b922f234cd67
prior_task=14ff8fca33db80fd8207d40e8b683135441a060d
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$base" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p0-a31-android-2026-12-31-7e48111c' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$task^^")" = "85a3975e01a1ede5846a41e09567fa36fde41716"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$base"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-wave1-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" 'c0c2a53cc964197d3ad1db2bad1719ec3de3b640' 'refs/heads/codex/a31-wave1-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 34151bccdd8ef272c97417930eab13881dab2067c0598831040467618c257fdd "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$base" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$parent" "$code" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" = 15
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$base...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$target...$code" >>"$pin/ancestry.txt"
printf '0\t1\n0\t2\n0\t3\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
ee909759b6668bed5a4d5ddc5eb7b40cc1412c7a4452838052954a3abc08bce0  candidate/android/RELEASE-SIGNING.md
bbdf6430188af5f75aecca5be53683afb1e543694c73dc43cc62ba56ca4fdb5c  candidate/android/app/build.gradle.kts
5158aee84e80d448cd8f798af1461e401ace1a5205e0fb17ad52d2937fa3a3dc  candidate/android/app/src/main/assets/index.html
c5ab22a746238ac2656695a88692bbb86c33d371754edbd24533a01f6ed88fb5  candidate/android/app/src/main/java/net/xgw/android/ConfigCheck.kt
f33f67b1050b27e6359487a9fc40d8bbf3fde4d6b00087c2212129505d38c6e4  candidate/android/app/src/main/java/net/xgw/android/MainActivity.kt
913fb4f152820ce03aefc339b2a659926fa8bfda658085fd1ece543c51d063e0  candidate/android/app/src/main/java/net/xgw/android/PanelPolicy.kt
bcd3f9023c6ab3011d1c08897ea88876e2628aa2c5ddef68f3a1e9251f19cec7  candidate/android/app/src/main/java/net/xgw/android/PhoneXray.kt
aeff2914e67e4236b68ca6820618f332c20e8cefd4f76402f6d35a2f425b79dc  candidate/android/app/src/main/java/net/xgw/android/VpnSession.kt
cab08c4de54279a4841e40e666cde35bf8adbd07e0db97c774d12a664a3570a3  candidate/android/app/src/main/java/net/xgw/android/XgwVpn.kt
a1aa17186b2bcec127235e020bd73d9fb6740e7191830f851251c20bcdcf78c4  candidate/android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
78cc4aef38c844ae7d366571e787b43eec4e3b51f60197592c48e22011834f29  candidate/android/app/src/test/java/net/xgw/android/PanelPolicyTest.kt
a8d30379c19c8f2c6778006bf039ba15bb23e23dd7d1f4913cd84d641426a84b  candidate/android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
193121517ebdcda2676f8bb1bba29a0cae7a3010ddae8836a975588e62d678b6  candidate/android/gradle.properties
89b54da75e87d66cb11575d073592378ed01658c340ad0b8621b7fcc22b9d37c  candidate/android/gradle/wrapper/gradle-wrapper.properties
b859c19684d6b9ce397c546339c63656ecce633fba5ed22115f519896a9e36fe  candidate/tests/test_verify_apk_update.py
f57c7813ac34e9748aae17ea04a89146d2a7eb22599204c656460a667674c594  candidate/android/apk/XGW-android-8.apk
a5a5c199ba02189ae8c46a334223371a20599d9c298ef65e7540ede4a3f72d59  candidate/android/gradlew
497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7  candidate/android/gradle/wrapper/gradle-wrapper.jar
9c26c2bafb885ef92219262942249e8e6ce254667ba858217bb401602ab5a555  candidate/android/build.gradle.kts
16c10c2663bdcc16476a3c0de5ad19ffdb7efb43a968f975b2285b65f1047705  candidate/android/settings.gradle.kts
b8f94e199d3416bd72ef1e0a8561b8736453a20d91d836dc4363a9d493144b49  candidate/android/app/src/main/AndroidManifest.xml
b11d336689680d629956999441ecb6969533bf509fb54233b6dffd8ba8101788  candidate/android/app/src/main/cpp/xgwrun.c
e89e36d98bed1f0f9af43151d8e6acccc8e9f4a1a884c9f2e6fd616c465be2c5  candidate/android/app/src/main/cpp/CMakeLists.txt
e884e7ef9c522a2e95e04a3ce0d49dfbe666a4a3c1a8ac4e559730e4736a6e08  candidate/android/app/src/main/assets/app.js
7343fda3c7f59839acbba26937c0c1f32811c88cc7d921acc11926505d0d544a  candidate/android/app/src/main/assets/app.css
4102f75ebfebd1fb8fc48b3ba27fee84b3ce914d84c2ad7c3dc7948b25160ff8  candidate/android/app/src/main/java/net/xgw/android/Gateway.kt
c4346372949544d1c18f6d4c052060b98e7e27c65e9686e80495f23dbd9204a4  candidate/android/app/src/main/java/net/xgw/android/Native.kt
8628a7291995e76acecab9e441ee323d52bb07f33bf221cab7ecfb1cfa7db9b0  candidate/android/app/src/main/java/net/xgw/android/Keys.kt
a62c26be4e0568f4349030167125b1535e2cc016f29ac8a8056ef5c390dbec17  candidate/android/verify_apk_update.py
b5bbefdc9972e2ba6a907115be0cfb6dc332c969734a705cad597a2f0cfd8c86  candidate/tests/test_appapi.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
ed484c01f89ae457b9a1713b480b32b5a4b1178df7b0cb2c857af868d67dfc46  candidate/docs/handoff/P1-ANDROID-UPDATE-PREFLIGHT-2026-11-30.md
d5a585fc093215c9bf36c7842366247945c9ff2d9b51fe2cdb843017f304c405  parent/android/RELEASE-SIGNING.md
3f4410d677ef21763357bf1a2f5dcc61b5a2ad07cd489f1a81746d366854d6d1  parent/android/app/build.gradle.kts
745cc6b7adbf5b77bfb4acd138227bceb989a418340a7ab638188f911e9d4e12  parent/android/app/src/main/assets/index.html
8a6f5110a3238774f2bdee57b3aff87606c99b4de67dfb6d01c8d02fd7f4ef16  parent/android/app/src/main/java/net/xgw/android/MainActivity.kt
c1800e0fa2063cc6636d8fb091bd9b6b844f74f683f3ce23fb3e2d6b4625d5d1  parent/android/app/src/main/java/net/xgw/android/PhoneXray.kt
21a38a925d3adde7f75320ff87970026e05dfda02eb9377bca9ec920cfa7b4d2  parent/android/app/src/main/java/net/xgw/android/XgwVpn.kt
f242add94b2098e110b92631a6ff85ba56ceceba0d2852b7052f348c9a8fca98  parent/android/gradle.properties
f487f50e57030e3b53e635d027ffda56f46269de373e34981d911f67a842228e  parent/android/gradle/wrapper/gradle-wrapper.properties
22bbc80cb8d6babbf0470e35ba09674f3b54c14451d0a9823fa143f325d3f298  parent/tests/test_verify_apk_update.py
f57c7813ac34e9748aae17ea04a89146d2a7eb22599204c656460a667674c594  parent/android/apk/XGW-android-8.apk
a5a5c199ba02189ae8c46a334223371a20599d9c298ef65e7540ede4a3f72d59  parent/android/gradlew
497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7  parent/android/gradle/wrapper/gradle-wrapper.jar
9c26c2bafb885ef92219262942249e8e6ce254667ba858217bb401602ab5a555  parent/android/build.gradle.kts
16c10c2663bdcc16476a3c0de5ad19ffdb7efb43a968f975b2285b65f1047705  parent/android/settings.gradle.kts
b8f94e199d3416bd72ef1e0a8561b8736453a20d91d836dc4363a9d493144b49  parent/android/app/src/main/AndroidManifest.xml
b11d336689680d629956999441ecb6969533bf509fb54233b6dffd8ba8101788  parent/android/app/src/main/cpp/xgwrun.c
e89e36d98bed1f0f9af43151d8e6acccc8e9f4a1a884c9f2e6fd616c465be2c5  parent/android/app/src/main/cpp/CMakeLists.txt
e884e7ef9c522a2e95e04a3ce0d49dfbe666a4a3c1a8ac4e559730e4736a6e08  parent/android/app/src/main/assets/app.js
7343fda3c7f59839acbba26937c0c1f32811c88cc7d921acc11926505d0d544a  parent/android/app/src/main/assets/app.css
4102f75ebfebd1fb8fc48b3ba27fee84b3ce914d84c2ad7c3dc7948b25160ff8  parent/android/app/src/main/java/net/xgw/android/Gateway.kt
c4346372949544d1c18f6d4c052060b98e7e27c65e9686e80495f23dbd9204a4  parent/android/app/src/main/java/net/xgw/android/Native.kt
8628a7291995e76acecab9e441ee323d52bb07f33bf221cab7ecfb1cfa7db9b0  parent/android/app/src/main/java/net/xgw/android/Keys.kt
a62c26be4e0568f4349030167125b1535e2cc016f29ac8a8056ef5c390dbec17  parent/android/verify_apk_update.py
b5bbefdc9972e2ba6a907115be0cfb6dc332c969734a705cad597a2f0cfd8c86  parent/tests/test_appapi.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  parent/tests/conftest.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  parent/pyproject.toml
ed484c01f89ae457b9a1713b480b32b5a4b1178df7b0cb2c857af868d67dfc46  parent/docs/handoff/P1-ANDROID-UPDATE-PREFLIGHT-2026-11-30.md
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  parent/docs/plans/MECHANISMS-2026-12-31.md
24b87fcf35fb86e6296e804e4f5e10cc8bd059a5c8b88270f49fe079798dad5d  parent/docs/handoff/NEXT_STEP.md
0b353ae3cb5191a43cd346c0ccb4faf17001e6c4fdd974a60de8362c11c7baf4  parent/docs/plans/ROADMAP.md
cc6734969c402791109661e2a030eb6b57f53945f1cbfd0312559ea17512aa06  parent/docs/plans/STATUS-INDEX.md
0da53ef5cb75e2927647bae251e1e4f8bd824643a37b61b2619ab961fe032eb2  previous-report/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.md
bb82e99908149fe9d1dd888fe677514ad0788c6f576d32039ef9999ff6ce13b0  previous-report/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.json
5153b0030298668e88a2234d9adf22662544f200675378b976b434f1aa9fcfaf  previous-task/docs/handoff/P0-A31-WAVE1-THINKCENTRE-2026-12-31.md
b0989ad2a016d2c2b452e74ca9fdb409a6a3863ee86d0bebbbc82fe714e86001  previous-task/docs/handoff/artifacts/xgw-p0-a31-wave1.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
f75d81cce535234c642aad53ba479189a6891120d7828eee4b6fc4d54e128daf  candidate.tar
ca6e77ae0cdda744b02b2635515ad951f7713413ab73740d1d8a63781f5473d3  parent.tar
a9abbaf716bbc80066ce25ef20a9140ece93467360cc231e7e3045e0395b4d4a  files
edcefc25b9b3195b11e18624c8269a969d6aabc39c6298a9a5ab29de15d46f3b  Xray-android-arm64-v8a.zip
48c266cdb9660dade968814e2f91d84e6aff534b7c3762ca3e385fb8aa475bd8  Xray-android-amd64.zip
9c0f7faeeb306cb14e4279a3e084ca6b596894089a0638e68a07c945a32c9e14  gradle-9.6.1-bin.zip
INPUTS
printf '%s  %s\n' eb6e90e8566a1b1fead82df6ff951a842f9cd7e33599f026e9dfcd5ab3e1dc55 "$input/sources.sha256" \
    53bfc8d95c2600a12df607dfd0296a497535fae17c782c3dd6a1684df6681b8b "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 68
while read -r hash path; do
    case "$path" in
        candidate/*) commit=$code ;;
        parent/*) commit=$parent ;;
        previous-report/*) commit=$previous ;;
        previous-task/*) commit=$prior_task ;;
        *) exit 1 ;;
    esac
    git show "$commit:${path#*/}" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
printf '%s\n' PIN=PASS SOURCES=PASS
~~~

## B. Входы и окружение

Три архива в конце inputs.sha256 возьмите только из ранее проверенного автономного набора. Переносите под точными именами. Gradle нужен для сборки, обе копии Xray нужны для распаковки ABI. Для отсутствующего архива укажите null, отметьте зависимую фазу BLOCKED и оставьте исходный манифест. Сверьте все доступные входы на обеих сторонах. На хосте используйте цикл SHA из раздела C с input из A. В VM передайте каталог input только для чтения и отдельный пустой том для результата. Запишите SHA образа до запуска, UTC, отсутствие сетевого адаптера с подготовки и идентификатор окружения. Сохраните ограничение времени жизни гостя. По истечении времени завершите гостя штатно и зафиксируйте фазу.

Используйте доверенный чистый Linux x86_64 с пользовательским SDK, Platform и Build Tools 36.0.0, cmdline-tools, JDK 17+, CMake 3.22.1, NDK 28.2.13676358. Нужен предзаполненный локальный кэш AGP и Kotlin из android/build.gradle.kts, WebKit 1.15.0, JUnit 4.13.2 и зависимостей приложения. Кэш в одноразовой VM без init-скриптов, свойств пользователя, ключей и учётных данных. При наличии только образа Python выполните доступные фазы. Ничего не выполняйте с носителя на хосте.

## C. Проверка в госте

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR по точкам монтирования. XGW_TEST_PY указывает на готовый интерпретатор с pytest. Сохраняйте статусы каждой команды и первую диагностику локально. Останавливайтесь при ошибке проверки целостности.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
out="$XGW_RESULT_DIR/p0-a31-android-2026-12-31-7e48111c"
mkdir -m 700 "$out" "$pin"/{candidate,parent,home,tmp,runtime,assets,keys}
input=$XGW_INPUT_DIR
printf '%s  %s\n' eb6e90e8566a1b1fead82df6ff951a842f9cd7e33599f026e9dfcd5ab3e1dc55 "$input/sources.sha256" \
    53bfc8d95c2600a12df607dfd0296a497535fae17c782c3dd6a1684df6681b8b "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && head -n 3 inputs.sha256 | sha256sum --strict -c -)
while read -r hash path; do
    if [[ -f "$input/$path" ]]; then
        printf '%s  %s\n' "$hash" "$input/$path" | sha256sum --strict -c -
    else
        printf 'MISSING %s\n' "$path"
    fi
done <"$input/inputs.sha256"
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 64 "$input/sources.sha256" | sha256sum --strict -c -)
cd "$pin/candidate"
test_py=${XGW_TEST_PY:-"$HOME/dns-env/bin/python"}
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen
export XGW_ROOT="$pin/root" PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1
unset XGW_ANDROID_KEYSTORE XGW_ANDROID_STORE_PASSWORD XGW_ANDROID_KEY_ALIAS
unset XGW_ANDROID_KEY_PASSWORD XGW_ANDROID_CERT_SHA256
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s\t%d\n' "$name" "$rc" >>"$out/phases"
    return "$rc"
}
~~~

### Независимые проверки

Укажите версии средств, SHA-256 исполняемых файлов, причины отсутствия. Используйте распакованные снимки в каталогах parent и candidate. Каждый вызов phase выполняйте отдельно, при ненулевом коде разберите лог и продолжите доступные фазы. Две фазы LINT закрывают оставшуюся проверку на точном родителе и проверяют изменение тестов. Если ruff отсутствует, сохраните BLOCKED для обеих.

~~~bash
(cd "$pin/parent" && phase LINT_PARENT ruff check --no-cache src vpn_ui tests) || :
phase LINT ruff check --no-cache src vpn_ui tests || :
phase PYTHON env PYTHONPATH=.:src:tests "$test_py" -B -m pytest -o addopts= -p no:cacheprovider \
    --tb=short -q --junitxml="$out/python.xml" tests/test_verify_apk_update.py tests/test_appapi.py || :
phase PANEL node --check android/app/src/main/assets/app.js || :
phase WEB_READS node tests/test_panel_reads_web.cjs || :
~~~

Проверьте 18 сценариев допуска обновления и все собранные случаи appapi. Запишите число уникальных тестов, ошибки и пропуски по каждому файлу. WEB_READS ожидает 46 успешных проверок. Различайте ошибку исходника, отсутствующее средство и недоступный ресурс.

### JVM и Android

При наличии SDK задайте ANDROID_HOME и GRADLE_USER_HOME на подготовленные каталоги VM по абсолютным путям, ANDROID_USER_HOME на пустой каталог в $pin. Используйте только предварительно сверенный локальный дистрибутив. Сверьте SHA-256 JAR wrapper `497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7`, URL и distributionSha256Sum из свойств. Gradle запускайте прямо из проверенного ZIP, чтобы исключить загрузки wrapper. Опишите заполненность кэша до сборки.

~~~bash
printf '%s  %s\n' 497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7 android/gradle/wrapper/gradle-wrapper.jar | sha256sum --strict -c -
for name in Xray-android-arm64-v8a Xray-android-amd64; do
    if [[ -f "$input/$name.zip" ]]; then
        mkdir -p "$pin/xray/$name"
        cp "$input/$name.zip" "$pin/xray/$name/$name.zip"
    fi
done
unzip -q "$input/gradle-9.6.1-bin.zip" -d "$pin"
gradle=(bash "$pin/gradle-9.6.1/bin/gradle" --offline --no-daemon --no-configuration-cache
    --no-build-cache --console=plain "-Pxgw.xrayDir=$pin/xray")
(cd android && phase VERSION_8 "${gradle[@]}" -Pxgw.versionCode=8 :app:help) || :
(cd android && phase JVM "${gradle[@]}" :app:testDebugUnitTest --tests 'net.xgw.android.*') || :
(cd android && phase UNSIGNED "${gradle[@]}" :app:verifyXgwReleaseSigning) || :
~~~

VERSION_8 требует ненулевой код и сообщение с диапазоном от 9 до 2100000000. UNSIGNED требует отказ из-за отсутствующих XGW_ANDROID_* при пустом окружении подписи. Ошибка загрузки зависимости или конфигурации не подтверждает эти отказы. Для JVM сверьте по XML 11 разных случаев, ConfigCheckTest 4, VpnSessionTest 4, PanelPolicyTest 3. Отдельно запишите, собрался ли полный MainActivity и код службы.

Если SDK или кэш недоступен, но в госте уже есть kotlinc, локальный JUnit 4.13.2 и Hamcrest, задайте их проверенные пути JUNIT4 и HAMCREST. Выполните независимую фазу JVM_LOCAL. Компиляция отдельных классов оставляет JVM и APK заблокированными. Не суммируйте повторы.

~~~bash
main=app/src/main/java/net/xgw/android
unit=app/src/test/java/net/xgw/android
(cd android && phase KOTLIN kotlinc "$main"/{ConfigCheck,PanelPolicy,VpnSession}.kt \
    "$unit"/{ConfigCheck,PanelPolicy,VpnSession}Test.kt -cp "$JUNIT4:$HAMCREST" \
    -include-runtime -d "$pin/unit.jar") || :
phase JVM_LOCAL java -cp "$pin/unit.jar:$JUNIT4:$HAMCREST" org.junit.runner.JUnitCore \
    net.xgw.android.{ConfigCheck,PanelPolicy,VpnSession}Test || :
~~~

### APK и допуск обновления

Перед запуском проверьте наличие aapt2, apksigner, apkanalyzer, android.jar, keytool и openssl. В том же госте из корня candidate используйте SDK и одноразовый PKCS12 в закрытом каталоге за пределами исходников. Запретите трассировку команд и вывод переменных. Для тестового ключа используйте [проверенную процедуру](https://github.com/1521572-lang/xgw/blob/7e48111c6db91672cbf7bc45e98efbfb5cf418af/docs/handoff/P1-ANDROID-UPDATE-PREFLIGHT-2026-11-30.md) с этим кандидатом. Достаточно одного временного ключа. Для сравнения с историческим APK используйте его исходную подпись.

~~~bash
set +x
D=$pin
mkdir -m 700 "$D/apks"
sdk=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}
AAPT2="$sdk/build-tools/36.0.0/aapt2"
SIGN="$sdk/build-tools/36.0.0/apksigner"
ANALYZE=${XGW_TEST_APKANALYZER:-$sdk/cmdline-tools/latest/bin/apkanalyzer}
JAR="$sdk/platforms/android-36/android.jar"
if [[ ! -x $ANALYZE ]]; then ANALYZE=$(command -v apkanalyzer || true); fi

cleanup_keys() {
    rm -f -- "$D/keys/alfa.p12" "$D/keys/beta.p12"
    unset XGW_TEST_KEY_PASSWORD XGW_ANDROID_KEYSTORE XGW_ANDROID_STORE_PASSWORD \
        XGW_ANDROID_KEY_PASSWORD XGW_ANDROID_KEY_ALIAS XGW_ANDROID_CERT_SHA256
}
trap cleanup_keys EXIT

fixture() {
    local name=$1 package=$2 version=$3 key=$4
    cat >"$D/apks/$name.xml" <<MANIFEST
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="$package"
          android:versionCode="$version" android:versionName="fixture">
    <uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36" />
    <application android:label="XGW fixture" />
</manifest>
MANIFEST
    "$AAPT2" link -I "$JAR" --manifest "$D/apks/$name.xml" -o "$D/apks/$name-unsigned.apk" ||
        return 1
    "$SIGN" sign --ks "$D/keys/$key.p12" --ks-key-alias fixture \
        --ks-pass env:XGW_TEST_KEY_PASSWORD --key-pass env:XGW_TEST_KEY_PASSWORD \
        --out "$D/apks/$name.apk" "$D/apks/$name-unsigned.apk"
}

export XGW_TEST_KEY_PASSWORD
XGW_TEST_KEY_PASSWORD=$(openssl rand -hex 24)
for key in alfa; do
keytool -genkeypair -keystore "$D/keys/$key.p12" -storetype PKCS12 \
-storepass:env XGW_TEST_KEY_PASSWORD -alias fixture -keyalg RSA -keysize 2048 \
-validity 3 -dname "CN=XGW $key acceptance only"
done
fixture old net.xgw.android 8 alfa
export XGW_ANDROID_KEYSTORE="$D/keys/alfa.p12" XGW_ANDROID_KEY_ALIAS=fixture
export XGW_ANDROID_STORE_PASSWORD="$XGW_TEST_KEY_PASSWORD" XGW_ANDROID_KEY_PASSWORD="$XGW_TEST_KEY_PASSWORD"
hash=$(keytool -exportcert -keystore "$XGW_ANDROID_KEYSTORE" -alias fixture \
    -storepass:env XGW_TEST_KEY_PASSWORD | sha256sum)
export XGW_ANDROID_CERT_SHA256=${hash%% *}
(cd android && phase APK "${gradle[@]}" :app:assembleRelease)
apk="$pin/candidate/android/app/build/outputs/apk/release/app-release.apk"
test -s "$apk"
phase SIGNATURE "$SIGN" verify --verbose --print-certs "$apk"
phase MANIFEST "$ANALYZE" manifest print "$apk"
verify=("$test_py" -I -B android/verify_apk_update.py --apksigner "$SIGN" --apkanalyzer "$ANALYZE")
phase UPDATE "${verify[@]}" "$D/apks/old.apk" "$apk" --expected-cert-sha256 "$XGW_ANDROID_CERT_SHA256"
phase HISTORICAL "${verify[@]}" android/apk/XGW-android-8.apk "$apk" || :
phase EQUAL "${verify[@]}" "$apk" "$apk" || :
phase PIN_MISMATCH "${verify[@]}" "$D/apks/old.apk" "$apk" --expected-cert-sha256 "$(printf '%064d' 0)" || :
cleanup_keys
~~~

APK должен собраться без свойства версии. Подтвердите одиночную подпись временного ключа, net.xgw.android, 9 и 0.2.0. UPDATE требует rc 0, APK_UPDATE=PASS, versionCode=8->9 и expected_cert=matched. HISTORICAL требует rc 1 и APK_UPDATE=REFUSED CERTIFICATE, EQUAL требует rc 1 и APK_UPDATE=REFUSED VERSION_CODE, PIN_MISMATCH требует rc 1 и APK_UPDATE=REFUSED EXPECTED_CERTIFICATE. Код 2 означает ошибку проверки. Зафиксируйте SHA APK и результаты сверки без материалов подписи. Если недоступна сборка, выполните доступную проверку старой подписи против самостоятельно созданной фикстуры new с кодом 9 по процедуре выше. Пометьте проверку реального кандидата BLOCKED.

## D. Критерии

| ID | Подтверждение |
|---|---|
| A31-P0.6 · процесс | ConfigCheckTest подтверждает завершение при отсутствии EOF, ограниченную диагностику при 1 МиБ, успешный выход и прерывание. В PhoneXray проверить очистку временного файла и замену конфига только при успехе. |
| A31-P0.6 · служба | VpnSessionTest подтверждает порядок STOP и START, поздний pid, прерывание паузы и однократный RELOAD. В XgwVpn проверьте отсутствие join и ожидания процесса на main, освобождение TUN, отсечение устаревших уведомлений и onRevoke. |
| A31-P0.6 · панель | PanelPolicyTest, PANEL и WEB_READS. Сверьте фактическую загрузку через WebViewAssetLoader и локальный HTTPS, запрет сети, file/content, сторонних URL и фреймов. До подписи допустимы только GET /api/state без тела и POST /api/act с телом. |
| A31-P1.3 · Android | Сверены Gradle ZIP и JAR, подтверждены версия, отказ кода 8, запрет неподписанной сборки и четыре решения допуска APK. Обновление с ключом владельца и сохранение данных на телефоне остаются в A4. |

## E. Один отчёт

Сохраните ancestry.txt из A в обезличенном виде и его SHA отдельно от гостевой ведомости. Для каждой фазы запишите статус, фактический rc, ожидаемый исход, счётчики и причину. Для отрицательных проверок обязателен точный маркер. Завершите сбор результатов в госте после очистки ключей.

~~~bash
(cd "$out" && find . -type f ! -name SHA256SUMS -printf '%P\0' | LC_ALL=C sort -z | xargs -0 -r sha256sum >SHA256SUMS)
(cd "$out" && sha256sum --strict -c SHA256SUMS)
~~~

Выключите VM, проверьте образ, повторно сверьте журнал SHA256SUMS после переноса. Передавайте только обезличенные данные. Не выносите из VM ключи, пароли, APK, кэши, служебные журналы подписи и пользовательские данные. Не публикуйте логи, пути пользователя и данные сертификатов.

Одним коммитом с [skip ci] в docs/thinkcentre-updates добавьте только `docs/reports/p0-a31-android-2026-12-31-7e48111c.md` и `docs/reports/p0-a31-android-2026-12-31-7e48111c.json` без force. Используйте фактический SHA отчётного коммита из Git при следующей сверке. Оба файла должны содержать UTC, job_id, task_sha, task_sha256, candidate_sha, parent, base, target, bundle_ref, bundle_sha256, docs_head, previous_report и обе суммы отчёта, 15 путей, ancestry.txt с 0/1, 0/2 и 0/3, версии SDK, JVM, Gradle и ruff, SHA образа до запуска, состояние сети с подготовки, версии зависимостей, признаки остановки и сверки входов и выходов. В JSON укажите inputs.files по всем шести именам, inputs.sources_sha256, inputs.inputs_sha256, artifact_hashes для каждого файла из SHA256SUMS, самого SHA256SUMS, ancestry.txt и двух входных ведомостей. Запишите точный порядок строк манифеста, чтобы воспроизвести его SHA. Для отсутствующих данных укажите null.

Фазы PIN, SOURCES, INPUTS, ENVIRONMENT, LINT_PARENT, LINT, PYTHON, PANEL, WEB_READS, VERSION_8, JVM, JVM_LOCAL, UNSIGNED, APK, SIGNATURE, MANIFEST, UPDATE, HISTORICAL, EQUAL, PIN_MISMATCH, CONTRACT, SHUTDOWN и OVERALL. Отдельно по четырём строкам D дайте исход и наблюдение. JVM_LOCAL резервная. PASS требует успешных обязательных фаз без пропусков и подтверждения ожидаемых отказов. При дефекте укажите FAIL, при отсутствии инструмента или готовых зависимостей BLOCKED. При смешанном результате отдайте приоритет подтверждённому дефекту. A4 на телефоне, ключ владельца, выпуск, обновление шлюза и живые окна вне задания.

Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
