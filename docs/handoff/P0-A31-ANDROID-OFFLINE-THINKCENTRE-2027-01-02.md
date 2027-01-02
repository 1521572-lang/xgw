# P0 · Автономная проверка Android 0.2.0 и конфигурации телефона

**Flash · задание `p0-a31-android-offline-2027-01-02-edc4bd82` · 2 января 2027 года.** Закройте доступные проверки A31-P0.6 и Android-части A31-P1.3. В [прошлом отчёте](https://github.com/1521572-lang/xgw/blob/9e4e843b67730c198aa42876749c30f09b58d713/docs/reports/p0-a31-android-2026-12-31-7e48111c.md) не хватало Android SDK, JDK, Gradle, Kotlin, JUnit, Hamcrest и трёх архивов. Проверьте новый помощник на синтетических входах. Отдельно используйте локальный Linux Xray из [приёмки первой волны](https://github.com/1521572-lang/xgw/blob/9bb673288219f0464cc28e215b34b922f234cd67/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.md) для конфигурации телефона. Проверьте наличие готовых инструментов и входов по каждой фазе. При наличии пары JDK и Kotlin с JUnit выполните независимые JVM-тесты даже без SDK. Для APK нужен полный набор. Исходники Android совпадают с `7e48111c6db91672cbf7bc45e98efbfb5cf418af`.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Используйте готовую автономную Ubuntu 24.04 amd64 под обычным пользователем, сеть выключена с подготовки, `-nic none`. Используйте только ранее подготовленные локальные данные. На хосте не запускайте код проекта, инструменты Android и сборки. В VM не скачивайте компоненты, не устанавливайте пакеты, не применяйте sudo, не обращайтесь к шлюзу, устройствам и рабочим данным. Не открывайте VPN и не запускайте CI. Для тестов допустимы только синтетические данные, локальные процессы и loopback. Не используйте ключ владельца, не публикуйте APK. Если отсутствует инструмент или вход, отметьте зависимую фазу BLOCKED и завершите независимые фазы. При нарушении изоляции или целостности остановитесь. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Кандидат | `edc4bd82cf21da25e6e7bc75483f3bbfa0567aed` |
| Родитель · приёмка R2 в VM | `4a1c111b4fbc7a6a2ada9098f7f3186fa668d6f4` |
| Исходники Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Объединение A31 и R6 | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| A31 / R6 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| main / общая база / R2 | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` / `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/a31-android-offline-20270102` |
| Бандл SHA-256 | `5d9f83cef61f69cea1555902a65731bcaee0f502df7566f554cce23299197dbf` |
| candidate.tar · 52766720 байт | `571ba530e45b5e5da6096021ed8056800b743c16300fd2f4899589d3aa2ad5ae` |
| files · 2 пути | `774bb469471e6595ff37162496bcbcfe50202a7540cc16c35ceb4607f920f19f` |
| sources.sha256 · 56 файлов кандидата и 12 свидетельств | `dc68e1f5a43988e230406aa252466f70d5c29b48d6a2ea22ec73fa81d649a52e` |
| inputs.sha256 · 8 строк с учётом отсутствующих входов | `dc3be754a7a929d9fade799f8264f5587d0b4f1127cdb0c3059d0264689eaa64` |
| ancestry.txt · 8 строк | `b9c9e18b26e64e0961ab8e283469776fc0cc2a83517b5c4192a4673e28ce6f21` |
| Предыдущий отчёт / ТЗ | `912b488112702bb7a2b578f8ad833a40075e6704` / `5153622093ce72974aa9e0332a38013a534f3c93` |
| Отчёт Android / ТЗ | `9e4e843b67730c198aa42876749c30f09b58d713` / `289b1e64080f4a9270e0cc942499e58f170c96c0` |
| Отчёт первой волны / ТЗ | `9bb673288219f0464cc28e215b34b922f234cd67` / `14ff8fca33db80fd8207d40e8b683135441a060d` |

## A. Привязка и входы

Запишите UTC начала. Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. В полной копии Git выполните команды в одной сессии Bash. Сверьте обе части каждого отчёта, связанное задание и бандл. Используйте только новое временное дерево.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=edc4bd82cf21da25e6e7bc75483f3bbfa0567aed
ref=refs/heads/codex/a31-android-offline-20270102
card=docs/handoff/P0-A31-ANDROID-OFFLINE-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p0-a31-android-offline.bundle
parent=4a1c111b4fbc7a6a2ada9098f7f3186fa668d6f4
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
sub=58b3281389036fa42a25a8b5f7aa589df1578e8a
old=cf36f302f41e354e34f79e7bc19fec073bdd0abf
prev=912b488112702bb7a2b578f8ad833a40075e6704
prevTask=5153622093ce72974aa9e0332a38013a534f3c93
anReport=9e4e843b67730c198aa42876749c30f09b58d713
anTask=289b1e64080f4a9270e0cc942499e58f170c96c0
waveReport=9bb673288219f0464cc28e215b34b922f234cd67
waveTask=14ff8fca33db80fd8207d40e8b683135441a060d
pin=$(mktemp -d /var/tmp/xgw-android.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$ref" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p0-a31-android-offline-2027-01-02-edc4bd82' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = "754e75540dfafb07a44b539fa92a23e8fff386e6"
test "$(git rev-parse "$prev^^")" = "$prevTask"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$sub"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-deferred-hosts-readiness-20270102' \
    'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/subscription-visibility-no-links-20261231' refs/heads/main refs/heads/integration/proton-ui-20261211 \
    refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-deferred-hosts-readiness-20270102' \
    "$android" 'refs/heads/codex/a31-android-20261231' "$sub" 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
while IFS= read -r line; do grep -Fx "$line" "$pin/refs"; done <"$pin/expected"
git show "$task:$bundle" >"$pin/candidate.bundle"
printf '%s  %s\n' 5d9f83cef61f69cea1555902a65731bcaee0f502df7566f554cce23299197dbf "$pin/candidate.bundle" | sha256sum --strict -c -
git bundle verify "$pin/candidate.bundle"
test "$(git bundle list-heads "$pin/candidate.bundle")" = "$code $ref"
git fetch --no-tags "$pin/candidate.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" -eq 2
git diff --exit-code "$parent" "$code" -- android README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$android" "$code" -- android
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
for key in parent android merge orig base target sub old; do
    printf '%s %s %s\n' "$key" "${!key}" "$(git rev-list --left-right --count "${!key}...$code")"
done >"$pin/ancestry.txt"
printf '%s  %s\n' b9c9e18b26e64e0961ab8e283469776fc0cc2a83517b5c4192a4673e28ce6f21 "$pin/ancestry.txt" | sha256sum --strict -c -
cat >"$input/sources.sha256" <<'SOURCES'
50d1543086f7a2059bed188ed9b79413d07bf9ad166b03db86ab173a8ef43799  candidate/android/.gitignore
ee909759b6668bed5a4d5ddc5eb7b40cc1412c7a4452838052954a3abc08bce0  candidate/android/RELEASE-SIGNING.md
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
c5ab22a746238ac2656695a88692bbb86c33d371754edbd24533a01f6ed88fb5  candidate/android/app/src/main/java/net/xgw/android/ConfigCheck.kt
4102f75ebfebd1fb8fc48b3ba27fee84b3ce914d84c2ad7c3dc7948b25160ff8  candidate/android/app/src/main/java/net/xgw/android/Gateway.kt
8628a7291995e76acecab9e441ee323d52bb07f33bf221cab7ecfb1cfa7db9b0  candidate/android/app/src/main/java/net/xgw/android/Keys.kt
f33f67b1050b27e6359487a9fc40d8bbf3fde4d6b00087c2212129505d38c6e4  candidate/android/app/src/main/java/net/xgw/android/MainActivity.kt
c4346372949544d1c18f6d4c052060b98e7e27c65e9686e80495f23dbd9204a4  candidate/android/app/src/main/java/net/xgw/android/Native.kt
913fb4f152820ce03aefc339b2a659926fa8bfda658085fd1ece543c51d063e0  candidate/android/app/src/main/java/net/xgw/android/PanelPolicy.kt
bcd3f9023c6ab3011d1c08897ea88876e2628aa2c5ddef68f3a1e9251f19cec7  candidate/android/app/src/main/java/net/xgw/android/PhoneXray.kt
aeff2914e67e4236b68ca6820618f332c20e8cefd4f76402f6d35a2f425b79dc  candidate/android/app/src/main/java/net/xgw/android/VpnSession.kt
cab08c4de54279a4841e40e666cde35bf8adbd07e0db97c774d12a664a3570a3  candidate/android/app/src/main/java/net/xgw/android/XgwVpn.kt
52d636a851767e9e274c31868a9930a7fe168046249bbb4c3d16a2e05049b1af  candidate/android/app/src/main/res/drawable/ic_launcher_background.xml
7178a532310a4706976778bd936d4e0337a4ae6461ee35afef2ae905519008cc  candidate/android/app/src/main/res/drawable/ic_launcher_foreground.xml
a6676f6e4ed98e913c5f75e6d8c1f36f2d36e8f03e680df4942579eeb8581465  candidate/android/app/src/main/res/drawable/ic_vpn.xml
6d0988175971f41bdc83eadb144af3d84c40052fa125e90edbe7d89227be4b25  candidate/android/app/src/main/res/mipmap-anydpi/ic_launcher.xml
a7de70446b01260ca501011c404a211f00414d622d1f806be74a61552ed3c6cb  candidate/android/app/src/main/res/values-night/themes.xml
9f24869866e5e9181daeb604959067e23033ef1c16f9d269148997be06ebc42a  candidate/android/app/src/main/res/values/strings.xml
5525c94d8ace233807c259ed3f31cae8bf39d7d6bfda253f9fb01c33dd89f064  candidate/android/app/src/main/res/values/themes.xml
4a710d5b6589c21658d525cc70195ed6e21161206b6a834fab58cb440925277d  candidate/android/app/src/main/res/xml/data_extraction_rules.xml
fd117fae659139df2bf06b406278ebf9e07184d82230e8d1b74d72dc67de34f1  candidate/android/app/src/main/res/xml/network_security_config.xml
a1aa17186b2bcec127235e020bd73d9fb6740e7191830f851251c20bcdcf78c4  candidate/android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
78cc4aef38c844ae7d366571e787b43eec4e3b51f60197592c48e22011834f29  candidate/android/app/src/test/java/net/xgw/android/PanelPolicyTest.kt
a8d30379c19c8f2c6778006bf039ba15bb23e23dd7d1f4913cd84d641426a84b  candidate/android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
9c26c2bafb885ef92219262942249e8e6ce254667ba858217bb401602ab5a555  candidate/android/build.gradle.kts
193121517ebdcda2676f8bb1bba29a0cae7a3010ddae8836a975588e62d678b6  candidate/android/gradle.properties
497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7  candidate/android/gradle/wrapper/gradle-wrapper.jar
89b54da75e87d66cb11575d073592378ed01658c340ad0b8621b7fcc22b9d37c  candidate/android/gradle/wrapper/gradle-wrapper.properties
a5a5c199ba02189ae8c46a334223371a20599d9c298ef65e7540ede4a3f72d59  candidate/android/gradlew
59328c7a17f673b1a63040bfb380a0c749e5d6df3406f7f18641060314cd9aa1  candidate/android/gradlew.bat
16c10c2663bdcc16476a3c0de5ad19ffdb7efb43a968f975b2285b65f1047705  candidate/android/settings.gradle.kts
a62c26be4e0568f4349030167125b1535e2cc016f29ac8a8056ef5c390dbec17  candidate/android/verify_apk_update.py
70533600adfc5715e74cd42d4d9ce06940699d7db0271fc2aedb085d56b4a55e  candidate/docs/helpers/android_offline_inputs.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
9858039d6cec7e40a8d3aa51c73b4e003e2e1f822587d71c6c6baba760f3a237  candidate/src/xgw/generator/phone.py
c4ea4d8585c95e05297fed2884a539b5619ac3d99c675de910d895800a0b3e5f  candidate/src/xgw/generator/validate.py
30f94c863f8506f1fe1b4c8b54b30096aa800de81b6fe0bdbb995149adc3b5a5  candidate/src/xgw/ui/app.js
be64e7a6ae366b6aada3b4560a76d01600c6a21269385027ddb325b70163a0e2  candidate/src/xgw/watch/appapi.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
698273f3411ae5b80677fed3dd3faf86a3d29a9faaa84e01a1ba46ee3e514eb5  candidate/tests/fake_tailscale.py
f9cc62ce4ca5f07241ab93213b9575949c60d6b4b6ccd66fcfce842a6f4722f0  candidate/tests/fixtures/golden/full_config.json
530481caa3b7f3c7417db5ad1b2728a90bd753393023db9bede53a58f12a398a  candidate/tests/phone_client.py
1867a0707c3da0d6a108208506f8b8efc0d25481eac13f8f1a1180d20c1e9ebd  candidate/tests/test_android_offline_inputs.py
42d46c64f84bc2905f840ac925c3b250c00a62ae24bfbf1d4addb75ec31b7c8d  candidate/tests/test_appapi.py
c4d67a1a7415a2e01644d4f8c93cf94faa26a7e10179b16d4eaddecfdf9a2e22  candidate/tests/test_panel.py
d215d7dc0a99defbd8750c444dbb5f4635a39e62ade5955b7f12bea8c0896c6c  candidate/tests/test_panel_reads_web.cjs
06527d914a70437849911c3b6bcf2952e892008313d4cc20d6bc5e971ebca4f1  candidate/tests/test_verify_apk_update.py
4001d8cb7a52584b8c74fe13a437826a170f945cc459b7b8a2f9780ef9feafc3  evidence/prev/docs/reports/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b.md
a85cf857a9a1bdde164eb5fca33e6fb328b625a029bf2312babc4012a189b4e4  evidence/prev/docs/reports/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b.json
5c8fe158d54360cd49c8ae8abb7d4cf1129590e1f48373ac752b9fd49e8ba3a0  evidence/prev/docs/handoff/P1-A31-DEFERRED-HOSTS-READINESS-THINKCENTRE-2027-01-02.md
2a04304362103e6d984bafa72899aec303347aaacea5f2040fb6b8c4f713d1b9  evidence/prev/docs/handoff/artifacts/xgw-p1-a31-deferred-hosts-readiness.bundle
7d1bf249b416771ee2e61d49a735acc251e4fc7663f6b5a198cf1c5d9ed76dcf  evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.md
55c2deb6c5c6832f4df12af0f383236ab0b9b603afcf8ade72ba0123feeca8af  evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.json
921cbe9d9ca4660a8b3d45731761ef5f75ba2e7f96920d98f7ce68df6404369d  evidence/an/docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md
34151bccdd8ef272c97417930eab13881dab2067c0598831040467618c257fdd  evidence/an/docs/handoff/artifacts/xgw-p0-a31-android.bundle
0da53ef5cb75e2927647bae251e1e4f8bd824643a37b61b2619ab961fe032eb2  evidence/wave/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.md
bb82e99908149fe9d1dd888fe677514ad0788c6f576d32039ef9999ff6ce13b0  evidence/wave/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.json
5153b0030298668e88a2234d9adf22662544f200675378b976b434f1aa9fcfaf  evidence/wave/docs/handoff/P0-A31-WAVE1-THINKCENTRE-2026-12-31.md
b0989ad2a016d2c2b452e74ca9fdb409a6a3863ee86d0bebbbc82fe714e86001  evidence/wave/docs/handoff/artifacts/xgw-p0-a31-wave1.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
571ba530e45b5e5da6096021ed8056800b743c16300fd2f4899589d3aa2ad5ae  candidate.tar
774bb469471e6595ff37162496bcbcfe50202a7540cc16c35ceb4607f920f19f  files
edcefc25b9b3195b11e18624c8269a969d6aabc39c6298a9a5ab29de15d46f3b  Xray-android-arm64-v8a.zip
48c266cdb9660dade968814e2f91d84e6aff534b7c3762ca3e385fb8aa475bd8  Xray-android-amd64.zip
9c0f7faeeb306cb14e4279a3e084ca6b596894089a0638e68a07c945a32c9e14  gradle-9.6.1-bin.zip
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
INPUTS
printf '%s  %s\n' dc68e1f5a43988e230406aa252466f70d5c29b48d6a2ea22ec73fa81d649a52e "$input/sources.sha256" \
    dc3be754a7a929d9fade799f8264f5587d0b4f1127cdb0c3059d0264689eaa64 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" -eq 68
test "$(wc -l <"$input/inputs.sha256")" -eq 8
while read -r hash file; do
    case "$file" in
        candidate/*) item="$code:${file#candidate/}" ;;
        evidence/prev/docs/reports/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b.md) item="$prev:docs/reports/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b.md" ;;
        evidence/prev/docs/reports/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b.json) item="$prev:docs/reports/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b.json" ;;
        evidence/prev/docs/handoff/P1-A31-DEFERRED-HOSTS-READINESS-THINKCENTRE-2027-01-02.md) item="$prevTask:docs/handoff/P1-A31-DEFERRED-HOSTS-READINESS-THINKCENTRE-2027-01-02.md" ;;
        evidence/prev/docs/handoff/artifacts/xgw-p1-a31-deferred-hosts-readiness.bundle) item="$prevTask:docs/handoff/artifacts/xgw-p1-a31-deferred-hosts-readiness.bundle" ;;
        evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.md) item="$anReport:docs/reports/p0-a31-android-2026-12-31-7e48111c.md" ;;
        evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.json) item="$anReport:docs/reports/p0-a31-android-2026-12-31-7e48111c.json" ;;
        evidence/an/docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md) item="$anTask:docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md" ;;
        evidence/an/docs/handoff/artifacts/xgw-p0-a31-android.bundle) item="$anTask:docs/handoff/artifacts/xgw-p0-a31-android.bundle" ;;
        evidence/wave/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.md) item="$waveReport:docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.md" ;;
        evidence/wave/docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.json) item="$waveReport:docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.json" ;;
        evidence/wave/docs/handoff/P0-A31-WAVE1-THINKCENTRE-2026-12-31.md) item="$waveTask:docs/handoff/P0-A31-WAVE1-THINKCENTRE-2026-12-31.md" ;;
        evidence/wave/docs/handoff/artifacts/xgw-p0-a31-wave1.bundle) item="$waveTask:docs/handoff/artifacts/xgw-p0-a31-wave1.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
(cd "$input" && head -n 2 inputs.sha256 | sha256sum --strict -c -)
~~~

Укажите абсолютные пути к ранее проверенным локальным каталогам XGW_ANDROID_INPUTS и XGW_XRAY_INPUTS, если они есть. Первый содержит три ZIP под именами из ведомости. Второй содержит Linux Xray 26.11.9, geoip.dat и geosite.dat из первой волны. При отсутствии части набора оставьте соответствующие строки в ведомости. Сохраните фактическое наличие каждого входа. На хосте только сверка SHA и перенос.

~~~bash
while read -r hash file; do
    case "$file" in
        candidate.tar|files) continue ;;
        *.zip) root=${XGW_ANDROID_INPUTS:-} ;;
        *) root=${XGW_XRAY_INPUTS:-} ;;
    esac
    if [[ -z "$root" ]]; then continue; fi
    [[ "$root" = /* && -d "$root" ]]
    if [[ ! -e "$root/$file" && ! -L "$root/$file" ]]; then continue; fi
    [[ -f "$root/$file" && ! -L "$root/$file" ]]
    printf '%s  %s\n' "$hash" "$root/$file" | sha256sum --strict -c -
    cp -- "$root/$file" "$input/$file"
    printf '%s  %s\n' "$hash" "$input/$file" | sha256sum --strict -c -
done <"$input/inputs.sha256"
~~~

Передайте в VM только input на носителе для чтения. Сохраните ancestry.txt и сведения Git отдельно. Размер образа рассчитывайте по фактическому объёму с запасом на метаданные. Используйте отдельный носитель результатов. Запишите хеш образа до запуска, состояние сети и режимы монтирования. При отсутствии всех шести внешних файлов обязательны четыре файла из Git.

## B. VM и проверка входов

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR на отдельные носители. Используйте одну сессию Bash внутри гостя. Путь XGW_TEST_PY указывает на готовый Python с pytest. Сохраняйте его как путь к исполняемому файлу в окружении, даже если это ссылка. Если в готовом образе есть JDK, SDK и кэш, задайте абсолютные JAVA_HOME, ANDROID_HOME и GRADLE_USER_HOME. Для Gradle используйте рабочую копию подготовленного локального кэша внутри VM, без ключей и пользовательских настроек. Укажите KOTLINC, JUNIT4 и HAMCREST как абсолютные пути к компилятору и двум JAR. Для apkanalyzer задайте XGW_TEST_APKANALYZER. Экспортируйте указанные переменные в окружение помощника. Когда инструментов нет, переменные оставьте пустыми. Запишите версии и SHA доступных инструментов без публикации путей. Признак наличия кэша проверяет только каталог. Полноту зависимостей подтверждает запуск Gradle с `--offline`.

~~~bash
set -euo pipefail
set +x
umask 077
[[ $EUID != 0 ]]
input=$(realpath -e "${XGW_INPUT_DIR:?}")
result=$(realpath -e "${XGW_RESULT_DIR:?}")
test "$(findmnt -no OPTIONS -T "$input" | tr , '\n' | grep -Fx ro)" = ro
test "$(findmnt -no SOURCE -T "$input")" != "$(findmnt -no SOURCE -T "$result")"
test "$(ls -A "$result" | grep -v '^lost+found$' || true)" = ""
test "$(ls /sys/class/net)" = lo
test_py=${XGW_TEST_PY:-"$HOME/dns-env/bin/python"}
[[ "$test_py" = /* && -x "$test_py" ]]
pin=$(mktemp -d /var/tmp/xgw-android.XXXXXXXX)
out="$pin/out"
mkdir -m 700 "$out" "$pin"/{home,tmp,runtime,root,candidate,assets,android-user,xray,keys,apks}
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
export ANDROID_USER_HOME="$pin/android-user" PYTHONDONTWRITEBYTECODE=1
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen PIP_NO_INDEX=1
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XRAY_LOCATION_ASSET XGW_REGEN_GOLDEN
unset XGW_ANDROID_KEYSTORE XGW_ANDROID_STORE_PASSWORD XGW_ANDROID_KEY_ALIAS
unset XGW_ANDROID_KEY_PASSWORD XGW_ANDROID_CERT_SHA256 XGW_TEST_KEY_PASSWORD
unset GRADLE_OPTS JAVA_TOOL_OPTIONS JDK_JAVA_OPTIONS
if [[ -n ${ANDROID_HOME:-} ]]; then
    export XGW_TEST_APKANALYZER=${XGW_TEST_APKANALYZER:-"$ANDROID_HOME/cmdline-tools/latest/bin/apkanalyzer"}
fi
if [[ -n ${JAVA_HOME:-} ]]; then export PATH="$JAVA_HOME/bin:$PATH"; fi
printf '%s  %s\n' dc68e1f5a43988e230406aa252466f70d5c29b48d6a2ea22ec73fa81d649a52e "$input/sources.sha256" \
    dc3be754a7a929d9fade799f8264f5587d0b4f1127cdb0c3059d0264689eaa64 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && head -n 2 inputs.sha256 | sha256sum --strict -c -)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
(cd "$pin" && head -n 56 "$input/sources.sha256" | sha256sum --strict -c -)
cd "$pin/candidate"
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s\t%d\n' "$name" "$rc" >>"$out/phases"
    return "$rc"
}
phase INPUTS "$test_py" -I -B docs/helpers/android_offline_inputs.py "$input" || {
    rc=$?
    if [[ $rc != 1 ]]; then exit "$rc"; fi
}
ready() {
    "$test_py" -I -B -c 'import json,sys
report=json.load(open(sys.argv[1]))
assert report["integrity"] == "OK"
sys.exit(0 if report["phases"][sys.argv[2]]["ready"] else 1)' "$out/INPUTS.log" "$1"
}
~~~

INPUTS с rc 0 означает наличие всех входов для XRAY и APK. Код 1 означает недостаток входов, при этом в JSON есть независимые признаки XRAY, JVM_LOCAL, GRADLE и APK. Код 2 означает недостоверный вход. При нём остановитесь и сохраните диагностику. Сверьте SHA всех присутствующих файлов с ведомостью. Если каталог кэша пуст, укажите это отдельно. Ключи и пароли в журнал не записывайте.

## C. Доступные проверки

Продолжайте независимые проверки, даже когда отсутствует SDK. Сохраните XML, фактическое число случаев, пропуски и первую ошибку. Для Python используйте только `$test_py`. Параметр `--basetemp` должен указывать на новый каталог для каждого прогона.

~~~bash
run_tests() {
    local name=$1
    shift
    phase "$name" env PYTHONPATH=.:src:tests "$test_py" -B -m pytest -o addopts= \
        -p no:cacheprovider --tb=short -q --basetemp="$pin/pytest-$name" \
        --junitxml="$out/$name.xml" "$@"
}
run_tests INVENTORY tests/test_android_offline_inputs.py || :
run_tests CONTRACTS tests/test_verify_apk_update.py tests/test_appapi.py \
    --deselect=tests/test_appapi.py::test_phone_config_passes_live_xray_test || :
phase PANEL node --check android/app/src/main/assets/app.js || :
phase WEB_READS node tests/test_panel_reads_web.cjs || :
if command -v ruff >/dev/null; then
    phase LINT ruff check --no-cache docs/helpers/android_offline_inputs.py \
        tests/test_android_offline_inputs.py tests/test_verify_apk_update.py || :
fi
if ready XRAY; then
    cp "$input"/{xray,geoip.dat,geosite.dat} "$pin/assets/"
    chmod 700 "$pin/assets/xray"
    (cd "$pin/assets" && tail -n 3 "$input/inputs.sha256" | sha256sum --strict -c -)
    XGW_XRAY_BIN="$pin/assets/xray" XRAY_LOCATION_ASSET="$pin/assets" \
        run_tests XRAY tests/test_appapi.py::test_phone_config_passes_live_xray_test || :
fi
~~~

INVENTORY ожидает 20 случаев без пропусков. Подтвердите отказ при подмене каждого из шести входов, повреждении JAR, ссылке и каталоге вместо файла. Убедитесь, что отсутствие SDK оставляет доступными локальный JVM и Linux Xray при наличии их входов. CONTRACTS ожидает 18 проверок APK и 59 проверок appapi. Последний сценарий вынесен в XRAY. В XRAY нужен один тест с двумя принятыми синтетическими конфигурациями без TUN и сетевого обмена. При отсутствии Linux Xray или его ресурсов укажите BLOCKED именно для XRAY. PANEL проверяет синтаксис, WEB_READS ожидает 46/46. Для отсутствующего Ruff укажите BLOCKED отдельно. Для каждого тестового модуля сверяйте уникальные ключи по XML.

### JVM отдельно от SDK

Если GRADLE недоступен или JVM не прошёл из-за отсутствия зависимости, используйте JVM_LOCAL при наличии его входов. Сначала скомпилируйте чистые Kotlin-классы, затем выполните 11 тестов. При ошибке компиляции сохраните первый отказ и не запускайте JAR. При повторном прохождении одного теста не суммируйте результаты.

~~~bash
local_tests() {
    local main=android/app/src/main/java/net/xgw/android
    local unit=android/app/src/test/java/net/xgw/android
    phase KOTLIN "$KOTLINC" "$main"/{ConfigCheck,PanelPolicy,VpnSession}.kt \
        "$unit"/{ConfigCheck,PanelPolicy,VpnSession}Test.kt -cp "$JUNIT4:$HAMCREST" \
        -include-runtime -d "$pin/unit.jar" || return 1
    phase JVM_LOCAL "$JAVA_HOME/bin/java" -cp "$pin/unit.jar:$JUNIT4:$HAMCREST" \
        org.junit.runner.JUnitCore net.xgw.android.{ConfigCheck,PanelPolicy,VpnSession}Test
}
if ! ready GRADLE && ready JVM_LOCAL; then local_tests || :; fi
~~~

Проверьте четыре случая ConfigCheckTest, четыре VpnSessionTest и три PanelPolicyTest. Для ConfigCheckTest нужны тайм-аут без EOF, обработка 1 МиБ, штатное завершение и прерывание. Для VpnSessionTest нужны порядок STOP/START, поздний pid, прерывание ожидания и однократный RELOAD. Для PanelPolicyTest проверьте строгое соответствие локальных ресурсов и двух разрешённых запросов. JVM_LOCAL подтверждает тесты этих классов. Отдельно укажите доступность сборки полного приложения.

## D. Gradle и APK при наличии входов

При отсутствии GRADLE отметьте зависимые фазы BLOCKED. При наличии используйте только сверенный ZIP. Запуск wrapper, скачивание, обновление кэша из сети и подмена настроек проекта запрещены. Если GRADLE доступен без Android-архивов, проведите VERSION_8, UNSIGNED и попробуйте JVM. Отсутствие архивов влияет на JVM, только если они нужны конкретной задаче Gradle.

~~~bash
if ready GRADLE; then
    "$test_py" -I -B -m zipfile -e "$input/gradle-9.6.1-bin.zip" "$pin"
    for name in Xray-android-arm64-v8a Xray-android-amd64; do
        if [[ -f "$input/$name.zip" ]]; then
            mkdir -m 700 "$pin/xray/$name"
            cp "$input/$name.zip" "$pin/xray/$name/$name.zip"
        fi
    done
    gradle=(bash "$pin/gradle-9.6.1/bin/gradle" --offline --no-daemon --no-configuration-cache
        --no-build-cache --console=plain "-Pxgw.xrayDir=$pin/xray")
    (cd android && phase VERSION_8 "${gradle[@]}" -Pxgw.versionCode=8 :app:help) || :
    (cd android && phase UNSIGNED "${gradle[@]}" :app:verifyXgwReleaseSigning) || :
    (cd android && phase JVM "${gradle[@]}" :app:testDebugUnitTest --tests 'net.xgw.android.*') || :
    if ! grep -Fxq $'JVM\t0' "$out/phases" && ready JVM_LOCAL; then local_tests || :; fi
fi
~~~

VERSION_8 требует отказ с диапазоном 9…2100000000. UNSIGNED требует отказ из-за отсутствующих XGW_ANDROID_* при пустом окружении подписи. Отсутствие зависимости не подтверждает ожидаемый отказ. Сверьте 11 уникальных случаев по XML, отсутствие пропусков и сборку MainActivity и XgwVpn. При недостатке локального кэша укажите недостающий модуль и BLOCKED для зависимой фазы. Отдельно проверьте, что PhoneXray сохраняет конфиг только после успешной проверки и удаляет временный файл, XgwVpn освобождает TUN, обрабатывает onRevoke и не ждёт процесс на main. Проверьте применение WebViewAssetLoader, запрет сети, file/content и фреймов, проверку PanelPolicy до вызова signed. Укажите, что подтверждено кодом, компиляцией и выполнением.

### Сборка с одноразовой подписью

Проводите только при наличии всех входов APK, проверенном дистрибутиве, доступном openssl и подтверждённых отрицательных проверках VERSION_8 и UNSIGNED. Используйте один временный ключ PKCS12 в госте вне исходников. При отсутствии SDK эту фазу пропустите. Сохраните только обезличенные результаты.

~~~bash
set +e
(
set -e
set +x
ready APK
grep -Fq "от 9 до 2100000000" "$out/VERSION_8.log"
grep -Fq "Для подписи XGW release задайте:" "$out/UNSIGNED.log"
D=$pin
sdk=$ANDROID_HOME
AAPT2="$sdk/build-tools/36.0.0/aapt2"
SIGN="$sdk/build-tools/36.0.0/apksigner"
ANALYZE=$XGW_TEST_APKANALYZER
JAR="$sdk/platforms/android-36/android.jar"

cleanup_keys() {
    rm -f -- "$D/keys/alfa.p12"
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
"$JAVA_HOME/bin/keytool" -genkeypair -keystore "$D/keys/alfa.p12" -storetype PKCS12 \
    -storepass:env XGW_TEST_KEY_PASSWORD -alias fixture -keyalg RSA -keysize 2048 \
    -validity 3 -dname "CN=XGW acceptance only"
fixture old net.xgw.android 8 alfa
export XGW_ANDROID_KEYSTORE="$D/keys/alfa.p12" XGW_ANDROID_KEY_ALIAS=fixture
export XGW_ANDROID_STORE_PASSWORD="$XGW_TEST_KEY_PASSWORD" XGW_ANDROID_KEY_PASSWORD="$XGW_TEST_KEY_PASSWORD"
hash=$("$JAVA_HOME/bin/keytool" -exportcert -keystore "$XGW_ANDROID_KEYSTORE" -alias fixture \
    -storepass:env XGW_TEST_KEY_PASSWORD | sha256sum)
export XGW_ANDROID_CERT_SHA256=${hash%% *}
(cd android && phase APK "${gradle[@]}" :app:assembleRelease)
apk="$pin/candidate/android/app/build/outputs/apk/release/app-release.apk"
test -s "$apk"
phase SIGNATURE "$SIGN" verify --verbose "$apk"
phase MANIFEST "$ANALYZE" manifest print "$apk"
sha256sum "$apk" >"$pin/apk.sha256"
"$test_py" -I -B -m zipfile -l "$apk" >"$pin/apk-layout.txt"
verify=("$test_py" -I -B android/verify_apk_update.py --apksigner "$SIGN" --apkanalyzer "$ANALYZE")
phase UPDATE "${verify[@]}" "$D/apks/old.apk" "$apk" --expected-cert-sha256 "$XGW_ANDROID_CERT_SHA256" || :
phase HISTORICAL "${verify[@]}" android/apk/XGW-android-8.apk "$apk" || :
phase EQUAL "${verify[@]}" "$apk" "$apk" || :
phase PIN_MISMATCH "${verify[@]}" "$D/apks/old.apk" "$apk" --expected-cert-sha256 "$(printf '%064d' 0)" || :
cleanup_keys
) >"$pin/signing-local.log" 2>&1
signing_rc=$?
set -e
if [[ $signing_rc != 0 ]]; then echo "Проверьте первый отказ в локальном журнале подписи."; fi
~~~

Сверьте единственную подпись временного ключа, net.xgw.android, versionCode 9, versionName 0.2.0, libxray.so для arm64-v8a, geoip.dat и geosite.dat. Проверьте состав APK по локальному списку `apk-layout.txt`. UPDATE требует rc 0, `APK_UPDATE=PASS`, `versionCode=8->9` и `expected_cert=matched`. HISTORICAL требует rc 1 и `APK_UPDATE=REFUSED CERTIFICATE`. EQUAL требует rc 1 и `APK_UPDATE=REFUSED VERSION_CODE`. PIN_MISMATCH требует rc 1 и `APK_UPDATE=REFUSED EXPECTED_CERTIFICATE`. Код 2 означает ошибку проверки. При сбое сборки сохраните первый отказ. После завершения подтвердите удаление ключа и сохраните только SHA-256 APK и результаты решений. Не переносите APK, пароли, данные сертификатов, кэш и журналы подписи.

## E. Завершение и один отчёт

Сохраните только обезличенные данные. Для каждой фазы запишите статус, фактический код возврата, счётчик и причину. Для отрицательных проверок укажите точный маркер. Сохраните сведения об исходных файлах, тестах и проверке образа. Файлы фаз с исходными путями и необработанные XML оставьте в VM. Отдельно запишите SHA-256 отчётов XML без публикации их содержимого.

~~~bash
test ! -e "$pin/keys/alfa.p12"
cp "$out/INPUTS.log" "$result/inputs.json"
cp "$out/phases" "$result/phases"
(cd "$out" && find . -maxdepth 1 -name '*.xml' -type f -print0 | \
    LC_ALL=C sort -z | xargs -0 -r sha256sum) >"$result/xml.sha256"
(cd "$result" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$result" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

Выключите VM, проверьте образ и повторно сверьте контрольные суммы после переноса. При остановке из-за нарушения целостности опишите доступные свидетельства и причину. При неполном наборе положительный результат независимой фазы сохраняется.

**Критерии.** PIN, SOURCES, INVENTORY, CONTRACTS, PANEL и WEB_READS должны пройти без ошибок и пропусков. XRAY проверяет оба варианта конфига телефона. A31-P0.6 требует подтверждения процесса, службы и панели по 11 JVM-тестам и сборки приложения. Для Android в A31-P1.3 нужны проверенные Gradle ZIP и JAR, отказ версии 8, отказ неподписанной сборки, APK и четыре решения допуска. При отсутствии SDK, JDK, кэша или архивов запишите BLOCKED для оставшихся критериев. JVM_LOCAL сохраняет отдельный результат. Локальная подпись подтверждает технический сценарий. Ключ владельца, проверка обновления на телефоне и сутки A4 остаются отдельными этапами.

**Публикация.** Добавьте только `docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. Укажите UTC, job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, android, merge, orig, sub, base, target, old, bundle_ref, bundle_sha256, предыдущие отчёты, задания и бандлы с SHA-256, два пути от родителя, SHA-256 ancestry.txt и все восемь строк. Подтвердите совпадение дерева android с исходным кандидатом. Укажите inputs.files по восьми именам, отсутствующие значения как null, sources_sha256, inputs_sha256, количество строк и результаты проверки каждого входа. Приложите обезличенный JSON помощника, состав инструментов, версии, доступность кэша и причины блокировок. Укажите SHA-256 выходных файлов, содержимое SHA256SUMS и SHA256SUMS.sha256. Отдельно дайте исходы по каждому критерию, фазы PIN, SOURCES, INPUTS, INVENTORY, CONTRACTS, PANEL, WEB_READS, LINT, XRAY, GRADLE, VERSION_8, UNSIGNED, JVM, KOTLIN, JVM_LOCAL, APK, SIGNATURE, MANIFEST, UPDATE, HISTORICAL, EQUAL, PIN_MISMATCH, SHUTDOWN и OVERALL. При дефекте укажите FAIL, при нехватке входов BLOCKED. При следующем задании используйте результаты уже пройденных фаз при совпадении исходников и входов.

Укажите `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Установка, выпуск и слияние в main требуют отдельного решения.
