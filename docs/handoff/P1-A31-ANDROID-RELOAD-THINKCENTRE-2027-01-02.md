# P1 · Android · Обновление списка серверов во время запуска VPN

**Flash · задание `p1-a31-android-reload-2027-01-02-772dcd5a` · 2 января 2027 года.** A31-P0.6. По коду обнаружено окно гонки. Фоновое сохранение списка во время запуска пропускает RELOAD при состоянии starting. Если RELOAD приходит до получения PID, родитель также теряет запрос. Проверьте прежний и новый автомат на синтетических PID в готовой изолированной VM. [Предыдущие 18 случаев JVM](https://github.com/1521572-lang/xgw/blob/52ff1b9b537f4da8a38d4dd3489a8ab889094007/docs/reports/p1-a31-android-reload-2027-01-02-772dcd5a.md) · [Последний отчёт](https://github.com/1521572-lang/xgw/blob/590a48395bae7b56d7e6230b606977ff931cef3c/docs/reports/p1-a31-android-release-2027-01-02-d0773996.md).

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Используйте тот же готовый образ Ubuntu 24.04 amd64 и проверенный носитель JDK, Kotlin, JUnit, Hamcrest из предыдущего прохода. Сеть выключена с подготовки, `-nic none`. В госте обычный пользователь, синтетические данные и локальные процессы. Без sudo, скачиваний, доустановки, сборки APK, подписи, подключения VPN, доступа к телефону, рабочему шлюзу и CI. При отсутствии инструмента укажите BLOCKED и завершите независимые проверки. При нарушении изоляции или целостности остановитесь. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Кандидат | `772dcd5a70cedabc48affd464cf2992e0dbec0e1` |
| Родитель · допуск APK | `d07739968b72668c21426b65332ef863d25ed1c2` |
| Исходники Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Объединение A31 и R6 | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| A31 / R6 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| main / общая база / R2 | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` / `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/a31-android-reload-20270102` |
| Бандл SHA-256 | `5dcfd5b58c143634a3232c61907ee67cc1bb2520237262aaef28eb7382df7c65` |
| candidate.tar · 52787200 байт | `1b98e9893dfbef87571703c023fe4789e063d01612c76520968e99f6d7bfeacf` |
| files · 4 пути · 226 байт | `ad839b681f056298be9a4de610eceb9e5b7c7ab138eb91ec5c67b53ebf00b3a5` |
| previous.kt · 2977 байт | `aeff2914e67e4236b68ca6820618f332c20e8cefd4f76402f6d35a2f425b79dc` |
| sources.sha256 · 46 файлов кандидата и 8 свидетельств | `85b6c2e4dc3f80cd509bdec55076160ac54bef6df75ddaf017e4da77455c33a0` |
| guest.sha256 · 46 файлов после распаковки | `6702df6415f0f24016efe6b4955dee684195aa19d9cede9c4907fe8e050dd944` |
| inputs.sha256 · 3 строки | `52361d14af23217cc9adf37da2dcda1a876fb78d8f55ba9189ce8a2e82fb4a53` |
| ancestry.txt · 8 строк | `ace258335a9f361bc885937e8c3bcbb7958b84aa95cea5a0e4b024eabb1629d4` |
| Ведомость поставки Linux · 710 файлов | `9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e` |
| Предыдущий отчёт / ТЗ | `590a48395bae7b56d7e6230b606977ff931cef3c` / `90fd070ec3b50524fa8cf92bd851f667282c7341` |
| Отчёт JVM / ТЗ | `52ff1b9b537f4da8a38d4dd3489a8ab889094007` / `584b0b7219d00ad32404a50ff070890231e6d4e7` |

## A. Привязка и входы

Запишите UTC начала. Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. В полной копии Git выполните команды в одной сессии Bash. Сверьте обе части двух отчётов, связанные задания и бандлы. Поля Android и merge в новой таблице относятся к исходной истории Android. Изменения кода сравнивайте с непосредственным родителем, а в android/app также с конфигурацией d0762d1c. Используйте только новое временное дерево.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=772dcd5a70cedabc48affd464cf2992e0dbec0e1
ref=refs/heads/codex/a31-android-reload-20270102
card=docs/handoff/P1-A31-ANDROID-RELOAD-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-android-reload.bundle
parent=d07739968b72668c21426b65332ef863d25ed1c2
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
sub=58b3281389036fa42a25a8b5f7aa589df1578e8a
old=cf36f302f41e354e34f79e7bc19fec073bdd0abf
prev=590a48395bae7b56d7e6230b606977ff931cef3c
prevTask=90fd070ec3b50524fa8cf92bd851f667282c7341
anReport=52ff1b9b537f4da8a38d4dd3489a8ab889094007
anTask=584b0b7219d00ad32404a50ff070890231e6d4e7
pin=$(mktemp -d /var/tmp/xgw-android.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$ref" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
head -n 8 "$pin/next" | grep -Fq 'p1-a31-android-reload-2027-01-02-772dcd5a'
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = "b39d8cb239705a99a20e73572269dc32c88211b6"
test "$(git rev-parse "$prev^^")" = "$prevTask"
test "$(git rev-parse "$anTask^")" = "bb22d34bbd1373f50c051156ef571c07a3725c5d"
git merge-base --is-ancestor "$anTask" "$anReport"
git merge-base --is-ancestor "$anReport" "$prev"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$sub"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-android-release-20270102' \
    'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/subscription-visibility-no-links-20261231' refs/heads/main refs/heads/integration/proton-ui-20261211 \
    refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-android-release-20270102' \
    "$android" 'refs/heads/codex/a31-android-20261231' "$sub" 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
while IFS= read -r line; do grep -Fx "$line" "$pin/refs"; done <"$pin/expected"
git show "$task:$bundle" >"$pin/candidate.bundle"
printf '%s  %s\n' 5dcfd5b58c143634a3232c61907ee67cc1bb2520237262aaef28eb7382df7c65 "$pin/candidate.bundle" | sha256sum --strict -c -
git bundle verify "$pin/candidate.bundle"
test "$(git bundle list-heads "$pin/candidate.bundle")" = "$code $ref"
git fetch --no-tags "$pin/candidate.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" -eq 4
git diff --exit-code "$parent" "$code" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --name-only d0762d1cb6b209aec479836b2a49ddade05e1f2d "$code" -- android/app | cmp - "$input/files"
git diff --name-only "$parent" "$code" -- android | cmp - "$input/files"
git show "$parent:android/app/src/main/java/net/xgw/android/VpnSession.kt" >"$input/previous.kt"
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
for key in parent android merge orig base target sub old; do
    printf '%s %s %s\n' "$key" "${!key}" "$(git rev-list --left-right --count "${!key}...$code")"
done >"$pin/ancestry.txt"
printf '%s  %s\n' ace258335a9f361bc885937e8c3bcbb7958b84aa95cea5a0e4b024eabb1629d4 "$pin/ancestry.txt" | sha256sum --strict -c -
cat >"$input/sources.sha256" <<'SOURCES'
281e95a6e7110bc9299892928c75f4542a5b2ff9ab3efff64302373c902beed0  candidate/.gitattributes
50d1543086f7a2059bed188ed9b79413d07bf9ad166b03db86ab173a8ef43799  candidate/android/.gitignore
88ceae87157b966d2085ac26f803d5b6e2f9b2681d757663b6099db54243f144  candidate/android/RELEASE-SIGNING.md
f57c7813ac34e9748aae17ea04a89146d2a7eb22599204c656460a667674c594  candidate/android/apk/XGW-android-8.apk
bbdf6430188af5f75aecca5be53683afb1e543694c73dc43cc62ba56ca4fdb5c  candidate/android/app/build.gradle.kts
8819a3a6381770afa6a5ae8dd1e6bbc8d82061bd74fb209ef867d059650d8f15  candidate/android/app/src/debug/res/values/strings.xml
8c5ad6b406af356027547fcb5655d7632cfcc404b1708aea57a9181ed700620f  candidate/android/app/src/debug/res/xml/network_security_config.xml
b8f94e199d3416bd72ef1e0a8561b8736453a20d91d836dc4363a9d493144b49  candidate/android/app/src/main/AndroidManifest.xml
7343fda3c7f59839acbba26937c0c1f32811c88cc7d921acc11926505d0d544a  candidate/android/app/src/main/assets/app.css
e884e7ef9c522a2e95e04a3ce0d49dfbe666a4a3c1a8ac4e559730e4736a6e08  candidate/android/app/src/main/assets/app.js
5158aee84e80d448cd8f798af1461e401ace1a5205e0fb17ad52d2937fa3a3dc  candidate/android/app/src/main/assets/index.html
e89e36d98bed1f0f9af43151d8e6acccc8e9f4a1a884c9f2e6fd616c465be2c5  candidate/android/app/src/main/cpp/CMakeLists.txt
b11d336689680d629956999441ecb6969533bf509fb54233b6dffd8ba8101788  candidate/android/app/src/main/cpp/xgwrun.c
58060759f0ccdd9a15363c5b293fe987e3e9efbab2fdc0c38d6c946cbd4b5d18  candidate/android/app/src/main/java/net/xgw/android/ConfigCheck.kt
4102f75ebfebd1fb8fc48b3ba27fee84b3ce914d84c2ad7c3dc7948b25160ff8  candidate/android/app/src/main/java/net/xgw/android/Gateway.kt
8628a7291995e76acecab9e441ee323d52bb07f33bf221cab7ecfb1cfa7db9b0  candidate/android/app/src/main/java/net/xgw/android/Keys.kt
ab1a4bf75bbb356557595c851550e18b5444d2c4f904d6e419bf7fb8daf0329b  candidate/android/app/src/main/java/net/xgw/android/MainActivity.kt
c4346372949544d1c18f6d4c052060b98e7e27c65e9686e80495f23dbd9204a4  candidate/android/app/src/main/java/net/xgw/android/Native.kt
913fb4f152820ce03aefc339b2a659926fa8bfda658085fd1ece543c51d063e0  candidate/android/app/src/main/java/net/xgw/android/PanelPolicy.kt
c483b64903b7d325f7aedf54c90b2ed76bb257a54a628b8486351531c5ca4a02  candidate/android/app/src/main/java/net/xgw/android/PhoneXray.kt
aed74dc804fce1f2c0e81a7a0a4877eb828d67a6468002451e4d2afa7655ae3a  candidate/android/app/src/main/java/net/xgw/android/VpnSession.kt
39eca5ee0e8f2530a8632e30f28cd3176e5351bddbbb76ec2b94dc06bd93b713  candidate/android/app/src/main/java/net/xgw/android/XgwVpn.kt
52d636a851767e9e274c31868a9930a7fe168046249bbb4c3d16a2e05049b1af  candidate/android/app/src/main/res/drawable/ic_launcher_background.xml
7178a532310a4706976778bd936d4e0337a4ae6461ee35afef2ae905519008cc  candidate/android/app/src/main/res/drawable/ic_launcher_foreground.xml
a6676f6e4ed98e913c5f75e6d8c1f36f2d36e8f03e680df4942579eeb8581465  candidate/android/app/src/main/res/drawable/ic_vpn.xml
6d0988175971f41bdc83eadb144af3d84c40052fa125e90edbe7d89227be4b25  candidate/android/app/src/main/res/mipmap-anydpi/ic_launcher.xml
a7de70446b01260ca501011c404a211f00414d622d1f806be74a61552ed3c6cb  candidate/android/app/src/main/res/values-night/themes.xml
9f24869866e5e9181daeb604959067e23033ef1c16f9d269148997be06ebc42a  candidate/android/app/src/main/res/values/strings.xml
5525c94d8ace233807c259ed3f31cae8bf39d7d6bfda253f9fb01c33dd89f064  candidate/android/app/src/main/res/values/themes.xml
4a710d5b6589c21658d525cc70195ed6e21161206b6a834fab58cb440925277d  candidate/android/app/src/main/res/xml/data_extraction_rules.xml
fd117fae659139df2bf06b406278ebf9e07184d82230e8d1b74d72dc67de34f1  candidate/android/app/src/main/res/xml/network_security_config.xml
f22f26c0ffd1645089a647ae340fa6519849c5cd28259ebdebb08900748441e9  candidate/android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
78cc4aef38c844ae7d366571e787b43eec4e3b51f60197592c48e22011834f29  candidate/android/app/src/test/java/net/xgw/android/PanelPolicyTest.kt
4959c9751bb6199e28d988e6a3fd6a8acd733c093465e96caa15356db19fd849  candidate/android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
9c26c2bafb885ef92219262942249e8e6ce254667ba858217bb401602ab5a555  candidate/android/build.gradle.kts
193121517ebdcda2676f8bb1bba29a0cae7a3010ddae8836a975588e62d678b6  candidate/android/gradle.properties
497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7  candidate/android/gradle/wrapper/gradle-wrapper.jar
89b54da75e87d66cb11575d073592378ed01658c340ad0b8621b7fcc22b9d37c  candidate/android/gradle/wrapper/gradle-wrapper.properties
a5a5c199ba02189ae8c46a334223371a20599d9c298ef65e7540ede4a3f72d59  candidate/android/gradlew
16c10c2663bdcc16476a3c0de5ad19ffdb7efb43a968f975b2285b65f1047705  candidate/android/settings.gradle.kts
1d7de3e53a0503c0ae92fb1ea0a438a793726f6ea625f7239d972f199ca7aec4  candidate/android/verify_apk_update.py
70533600adfc5715e74cd42d4d9ce06940699d7db0271fc2aedb085d56b4a55e  candidate/docs/helpers/android_offline_inputs.py
1867a0707c3da0d6a108208506f8b8efc0d25481eac13f8f1a1180d20c1e9ebd  candidate/tests/test_android_offline_inputs.py
42d46c64f84bc2905f840ac925c3b250c00a62ae24bfbf1d4addb75ec31b7c8d  candidate/tests/test_appapi.py
d215d7dc0a99defbd8750c444dbb5f4635a39e62ade5955b7f12bea8c0896c6c  candidate/tests/test_panel_reads_web.cjs
5fac9702f61469abad3bcc7fa76e7cabd708dd5152b2f302621f915aee68d780  candidate/tests/test_verify_apk_update.py
388deec4340633a69e88d4806c06c091792ecf3b0b8845bbbd5fdc0c7720b8f5  evidence/prev/docs/reports/p1-a31-android-release-2027-01-02-d0773996.md
72475e03886964e310981454e8f672c9bad06be2073413986a4635f736881c35  evidence/prev/docs/reports/p1-a31-android-release-2027-01-02-d0773996.json
ff361cae5464ffa3e28c651dff4558cc1c2a533f7a5bbdcd3fed5c7884b40db9  evidence/prev/docs/handoff/P1-A31-ANDROID-RELEASE-THINKCENTRE-2027-01-02.md
f85a14f9e19ebefb08a93bf7e2550e63541a2e949bb9780b2dd6dbf93979a88b  evidence/prev/docs/handoff/artifacts/xgw-p1-a31-android-release.bundle
45b05835a16aea657c45dc24292d9be62875b36ba8801b76db00db29994f7310  evidence/an/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md
6d1ce2b61f0d6b9590c4f02ca0f936a4d83c24af1ef9989a2931ab44a12593ec  evidence/an/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.json
cbfd845ab4aba1c99d9faeeb25f508a3f5b98efd61b9e343c7535b1761c3b9ca  evidence/an/docs/handoff/P0-A31-ANDROID-CONFIG-THINKCENTRE-2027-01-02.md
f68fe2ac9b27a349757ae06564d77a340d10006ba51a6d081289e7cc6380e87c  evidence/an/docs/handoff/artifacts/xgw-p0-a31-android-config.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
1b98e9893dfbef87571703c023fe4789e063d01612c76520968e99f6d7bfeacf  candidate.tar
ad839b681f056298be9a4de610eceb9e5b7c7ab138eb91ec5c67b53ebf00b3a5  files
aeff2914e67e4236b68ca6820618f332c20e8cefd4f76402f6d35a2f425b79dc  previous.kt
INPUTS
printf '%s  %s\n' 85b6c2e4dc3f80cd509bdec55076160ac54bef6df75ddaf017e4da77455c33a0 "$input/sources.sha256" \
    52361d14af23217cc9adf37da2dcda1a876fb78d8f55ba9189ce8a2e82fb4a53 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" -eq 54
test "$(wc -l <"$input/inputs.sha256")" -eq 3
while read -r hash file; do
    case "$file" in
        candidate/*) item="$code:${file#candidate/}" ;;
        evidence/prev/docs/reports/p1-a31-android-release-2027-01-02-d0773996.md) item="$prev:docs/reports/p1-a31-android-release-2027-01-02-d0773996.md" ;;
        evidence/prev/docs/reports/p1-a31-android-release-2027-01-02-d0773996.json) item="$prev:docs/reports/p1-a31-android-release-2027-01-02-d0773996.json" ;;
        evidence/prev/docs/handoff/P1-A31-ANDROID-RELEASE-THINKCENTRE-2027-01-02.md) item="$prevTask:docs/handoff/P1-A31-ANDROID-RELEASE-THINKCENTRE-2027-01-02.md" ;;
        evidence/prev/docs/handoff/artifacts/xgw-p1-a31-android-release.bundle) item="$prevTask:docs/handoff/artifacts/xgw-p1-a31-android-release.bundle" ;;
        evidence/an/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md) item="$anReport:docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md" ;;
        evidence/an/docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.json) item="$anReport:docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.json" ;;
        evidence/an/docs/handoff/P0-A31-ANDROID-CONFIG-THINKCENTRE-2027-01-02.md) item="$anTask:docs/handoff/P0-A31-ANDROID-CONFIG-THINKCENTRE-2027-01-02.md" ;;
        evidence/an/docs/handoff/artifacts/xgw-p0-a31-android-config.bundle) item="$anTask:docs/handoff/artifacts/xgw-p0-a31-android-config.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
(cd "$input" && sha256sum --strict -c inputs.sha256)
head -n 46 "$input/sources.sha256" >"$input/guest.sha256"
printf '%s  %s\n' 6702df6415f0f24016efe6b4955dee684195aa19d9cede9c4907fe8e050dd944 "$input/guest.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/guest.sha256")" -eq 46
test "$(find "$input" -maxdepth 1 -type f | wc -l)" -eq 6
~~~

Передайте шесть файлов из input на носителе только для чтения. В previous.kt должен быть ровно один файл VpnSession.kt родителя. Отдельно сохраните ancestry.txt и сведения Git. Используйте отдельные носители инструментов и результатов. gradlew.bat исключён из списка сверки исходников из-за преобразования окончаний строк. Не запускать Gradle, Xray, Android, сетевые инструменты, эмулятор и APK.

## B. Изоляция и подготовка JVM

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR на отдельные носители. Возьмите проверенный набор из предыдущего прогона. Укажите абсолютные пути JAVA_HOME, KOTLINC, JUNIT4 и HAMCREST. Сверьте локальную ведомость и зафиксируйте SHA-256 инструментов. Убедитесь, что в `conf/security` JDK нет битых ссылок и ссылок за пределы подготовленного набора. В предыдущем проходе был использован OpenJDK 21.0.13.1, Kotlin 2.3.20, JUnit 4.13.2 и локальный набор Hamcrest. Запишите фактические версии и отличия. При недоступном наборе выполните проверки Git и архива.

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
pin=$(mktemp -d /var/tmp/xgw-android-reload.XXXXXXXX)
out="$pin/out"
mkdir -m 700 "$out" "$pin"/{home,tmp,runtime,root,candidate}
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
unset JAVA_TOOL_OPTIONS JDK_JAVA_OPTIONS GRADLE_OPTS
printf '%s  %s\n' 85b6c2e4dc3f80cd509bdec55076160ac54bef6df75ddaf017e4da77455c33a0 "$input/sources.sha256" \
    52361d14af23217cc9adf37da2dcda1a876fb78d8f55ba9189ce8a2e82fb4a53 "$input/inputs.sha256" \
    6702df6415f0f24016efe6b4955dee684195aa19d9cede9c4907fe8e050dd944 "$input/guest.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
(cd "$pin" && sha256sum --strict -c "$input/guest.sha256") >"$out/guest-check.log"
test "$(wc -l <"$out/guest-check.log")" -eq 46
cd "$pin/candidate"
main=android/app/src/main/java/net/xgw/android
unit=android/app/src/test/java/net/xgw/android
grep -Fq 'val problem = saveCheckedConfig(config, text, ::test)' "$main/PhoneXray.kt"
grep -Fq 'return checkConfigProcess(process)' "$main/PhoneXray.kt"
grep -Fq 'if (problem.isNotEmpty()) return problem' "$main/PhoneXray.kt"
grep -Fq 'if (previous?.isAlive == true)' "$main/VpnSession.kt"
grep -Fq 'tun.use { loop(session, it.fd) }' "$main/XgwVpn.kt"
grep -Fq 'session?.shutdown()' "$main/XgwVpn.kt"
grep -Fq 'if (active === session)' "$main/XgwVpn.kt"
grep -Fq '"starting", "on" -> XgwVpn.send(this, XgwVpn.RELOAD)' "$main/MainActivity.kt"
grep -Fq 'while (session.beginLaunch())' "$main/XgwVpn.kt"
grep -Fq 'if (session.started(child)) publish(session, "on", "", servers)' "$main/XgwVpn.kt"
grep -Fq 'stopSelfResult(startId)' "$main/XgwVpn.kt"
grep -Fq 'if (!stopping && (launching || pid > 0) && !reloading)' "$main/VpnSession.kt"
test "$(grep -c '@Test' "$unit/VpnSessionTest.kt")" -eq 11
printf '%s\n' 'GUEST=PASS FILES=46' >"$out/summary"
~~~

В LINKAGE проверьте по исходникам порядок операций в четырёх местах. Результат по Android укажите как просмотр исходников.

1. В MainActivity успешному обновлению предшествует сохранение проверенного файла. При отказе нет запроса RELOAD. В состоянии starting или on запрос отправляется, в off и error отсутствует. Проверьте два пути обновления в app.js.
2. В XgwVpn при пустом active команда RELOAD завершает запрос через stopSelfResult и START_NOT_STICKY. Установление TUN остаётся в рабочем потоке.
3. В loop отметка beginLaunch стоит до чтения числа серверов и Native.start. Для устаревшего PID пропущена публикация on, сохранены waitFor и exited в finally. STOP имеет приоритет. Упорядоченная перезагрузка проходит до увеличения счётчика аварий.
4. В VpnSession нет ожидания завершения процесса на главном потоке. Сверьте блокировки, принадлежность PID, очистку reloading, сохранение прежнего ограничения одной активной сессии. Запишите итог в summary.

## C. Проверка изменённых классов## C. Сравнение на JVM

Для BASELINE воспроизведите потерю запроса в прежнем VpnSession: одна имитация RELOAD до выдачи PID, затем появление PID. Для кандидата проверьте такой же порядок с явным началом попытки. В обеих подменах исполнитель синхронный. В JUnit отдельно есть настоящий рабочий поток с барьерами и очередь. JAR остаются в VM. Для всех команд используйте один Bash с окружением B.

~~~bash
[[ "${JAVA_HOME:?}" = /* && "${KOTLINC:?}" = /* && "${JUNIT4:?}" = /* && "${HAMCREST:?}" = /* ]]
[[ -x "$JAVA_HOME/bin/java" && -x "$KOTLINC" && -r "$JUNIT4" && -r "$HAMCREST" ]]
test -r "$JAVA_HOME/conf/security/java.security"
test -z "$(find "$JAVA_HOME/conf/security" -xtype l -print -quit)"
export JAVA_HOME PATH="$JAVA_HOME/bin:$PATH"
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s\t%d\n' "$name" "$rc" >>"$out/phases"
    return "$rc"
}
phase JAVA "$JAVA_HOME/bin/java" -version
phase KOTLIN_VERSION "$KOTLINC" -version
cat >"$pin/LatePid.kt" <<'KT'
package net.xgw.android

import java.util.concurrent.Executor

fun main() {
    val signals = mutableListOf<Int>()
    val session = VpnSession(VpnLifecycle(Executor { it.run() }), { signals.add(it) }, { error("force") })
    // BEGIN
    session.reload()
    check(signals.isEmpty())
    session.started(17)
    session.exited()
    println("SIGNALS=" + signals.size + " RELOAD=" + session.wasReloaded())
}
KT
sed 's|    // BEGIN|    check(session.beginLaunch())|' "$pin/LatePid.kt" >"$pin/Updated.kt"
if phase BASE_COMPILE "$KOTLINC" "$input/previous.kt" "$pin/LatePid.kt" \
    -include-runtime -d "$pin/before.jar"; then
    phase BASELINE "$JAVA_HOME/bin/java" -Djava.io.tmpdir="$pin/tmp" \
        -cp "$pin/before.jar" net.xgw.android.LatePidKt || :
fi
if phase NEW_COMPILE "$KOTLINC" "$main/VpnSession.kt" "$pin/Updated.kt" \
    -include-runtime -d "$pin/after.jar"; then
    phase CANDIDATE "$JAVA_HOME/bin/java" -Djava.io.tmpdir="$pin/tmp" \
        -cp "$pin/after.jar" net.xgw.android.UpdatedKt || :
fi
if phase KOTLIN "$KOTLINC" "$main"/{ConfigCheck,VpnSession,PanelPolicy}.kt \
    "$unit"/{ConfigCheck,VpnSession,PanelPolicy}Test.kt -cp "$JUNIT4:$HAMCREST" \
    -include-runtime -d "$pin/unit.jar"; then
    phase JVM_LOCAL "$JAVA_HOME/bin/java" -Djava.io.tmpdir="$pin/tmp" \
        -cp "$pin/unit.jar:$JUNIT4:$HAMCREST" org.junit.runner.JUnitCore \
        net.xgw.android.{ConfigCheck,VpnSession,PanelPolicy}Test || :
fi
~~~

Ожидания при коде 0. BASELINE выдаёт только `SIGNALS=0 RELOAD=false`. CANDIDATE выдаёт только `SIGNALS=1 RELOAD=true`. Если класс не скомпилировался, зафиксируйте первый сбой и выполните остальные независимые фазы. Никаких внешних процессов из имени синтетического PID запускать нельзя. Оба сценария отдельно от JUnit.

| Критерий | Что сверить |
|---|---|
| Окно запуска | `reloadDuringNativeStartRetiresLateChildOnce`. До PID не послано сигналов, два RELOAD дают один TERM для 71. Первый запуск отклонён, второй для 72 принят, причина считана единожды. |
| Между попытками | `reloadBeforeLaunchAndBetweenAttemptsNeedsNoSignal`. Обновление до старта и во время паузы оставляет следующий запуск без дополнительного перезапуска. |
| Остановка | `stopWinsOverReloadDuringLaunch`. После STOP ожидается ровно один force для 91. Новый запуск отклонён. |
| Смена сеанса | `lateReloadDoesNotSignalAnotherSession`. После закрытия старой сессии даже тот же PID в новой сессии не получает сигнал от старой. |
| Повтор | `repeatedUpdatesDuringRestartRetireEachObsoleteChildOnce`. Устаревшие 111 и 112 получают по одному сигналу, 113 принят. |
| Пересечение потоков | `backgroundSaveWhileWorkerIsStartingReachesNextLaunch`. При выполнении фонового обновления на барьере запуск 121 получает сигнал, опубликован только 122. Не заменяйте барьеры таймерами. |
| Регрессия | 18 прежних случаев из отчёта JVM. Всего 24 без пропусков. ConfigCheckTest 10, VpnSessionTest 11, PanelPolicyTest 3. Сверьте число методов с Kotlin и вывод JUnitCore. |

## D. Выходы

Сохраните только обезличенные данные. Для каждой фазы запишите статус, фактический код возврата и причину. Добавьте в `$out/summary` число случаев по классам, итоги BASELINE, CANDIDATE, JVM_LOCAL и LINKAGE. Логи храните локально. Для результатов используйте обычные файлы в новом каталоге, отдельном от `lost+found`.

~~~bash
deliver="$result/android-reload"
mkdir -m 700 "$deliver"
cp "$out/summary" "$deliver/summary"
if [[ -f "$out/phases" ]]; then cp "$out/phases" "$deliver/phases"; fi
(cd "$out" && find . -maxdepth 1 -name '*.log' -type f -print0 | \
    LC_ALL=C sort -z | xargs -0 -r sha256sum) >"$deliver/logs.sha256"
(cd "$deliver" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$deliver" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

Выключите VM, сверьте хеш образа, состояние диска и ведомости после переноса. Укажите UTC, причину любого отказа, результаты независимых фаз. PASS относится к этому блоку при совпадении привязок, 46/46 файлов, LINKAGE, BASELINE, CANDIDATE, 24/24 тестах без пропусков и штатном завершении. FAIL для воспроизводимого дефекта. BLOCKED для недоступного инструмента. При нарушении целостности остановитесь. Не переносите в отчёт данные устройств, конфигурации, пользовательские пути, необработанные логи и JAR.

**Один отчёт.** Опубликуйте `docs/reports/p1-a31-android-reload-2027-01-02-772dcd5a.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, android, merge, orig, sub, base, target, old, bundle_ref, bundle_sha256, previous_report, previous_task, android_report, android_task и SHA-256 обеих частей отчётов, заданий и бандлов. Включите четыре пути, восемь строк ancestry и SHA-256 ancestry.txt, все три входа, три ведомости и число строк. В JSON укажите inputs.files, inputs.sources_sha256, inputs.inputs_sha256, inputs.guest_sha256, changed_files, ancestry.content, ancestry.sha256, toolchain, tests, phases, outcomes, criteria, artifact_hashes, shutdown. Сверьте три строки входов в Markdown и JSON, включая размер и хеш previous.kt. Приведите SHA-256 каждого выхода, содержимое SHA256SUMS, logs.sha256 и SHA256SUMS.sha256. Укажите результаты PIN, SOURCES, INPUTS, GUEST, LINKAGE, JAVA, KOTLIN_VERSION, BASE_COMPILE, BASELINE, NEW_COMPILE, CANDIDATE, KOTLIN, JVM_LOCAL, SHUTDOWN и OVERALL. Для отсутствующих значений укажите null.

Границы отчёта. Укажите результаты шести новых случаев раздельно, итог 18 прежних, сигналы для каждой из двух подмен, факт проверки порядка вызовов только по исходникам, отсутствие сборки и телефонного прогона. Статус APK и недостающие зависимости предыдущей фазы сохраните. Укажите CI=NOT_RUN, APK_BUILD=NOT_RUN, REAL_SIGNING=NOT_RUN, PHONE=NOT_RUN, LIVE_VPN=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. При сбое зафиксируйте первую обезличенную причину.
