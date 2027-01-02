# P0 · Android · Сохранение проверенного конфига и остановка VPN

**Flash · задание `p0-a31-android-config-2027-01-02-d0762d1c` · 2 января 2027 года.** Для A31-P0.6 проверьте шесть новых сценариев сохранения конфига и один сценарий отказа повторного запуска службы. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/bb22d34bbd1373f50c051156ef571c07a3725c5d/docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.md) подтвердил 11 локальных тестов JVM. В этом задании проверьте изменённые классы и их регрессию. Сборка Android ждёт трёх ZIP, кэша Gradle и SDK в VM. Сохраните результат предыдущего запуска для остальных фаз.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Используйте тот же готовый образ Ubuntu 24.04 amd64 и проверенный носитель JDK, Kotlin, JUnit, Hamcrest из предыдущего прохода. Сеть выключена с подготовки, `-nic none`. В госте обычный пользователь, синтетические данные и локальные процессы. Без sudo, скачиваний, доустановки, сборки APK, подписи, подключения VPN, доступа к телефону, рабочему шлюзу и CI. При отсутствии инструмента укажите BLOCKED и завершите независимые проверки. При нарушении изоляции или целостности остановитесь. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Кандидат | `d0762d1cb6b209aec479836b2a49ddade05e1f2d` |
| Родитель · автономная проверка | `edc4bd82cf21da25e6e7bc75483f3bbfa0567aed` |
| Исходники Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Объединение A31 и R6 | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| A31 / R6 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| main / общая база / R2 | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` / `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/a31-android-config-20270102` |
| Бандл SHA-256 | `f68fe2ac9b27a349757ae06564d77a340d10006ba51a6d081289e7cc6380e87c` |
| candidate.tar · 52776960 байт | `ebe2bdbbcb031a1599026833c3b8231854162ebc4d0a518eddca20c886c4ec5c` |
| files · 4 пути | `d5e628d69212d0b3fff31ddd909a1c1823e86ba0f5ea9938dd447ec6a47929fc` |
| sources.sha256 · 47 файлов кандидата и 8 свидетельств | `7eb9025de8b427cda7423b2bb302ae9141fbd0550d457564a14bde942b239759` |
| guest.sha256 · 47 файлов после распаковки | `beacfa582d25e0961daf236c293c27361de54a2e05ff455b455ce14fb6aa5db1` |
| inputs.sha256 · 2 строки | `b4aea6aac8886c6fbe2431568d9c36ac5975b5473c4379d41ce313e39cf9c33b` |
| ancestry.txt · 8 строк | `679eebd06982ad87b8c48937d75212ca947424ae1ea9ae8bca715cea4f375975` |
| Предыдущий отчёт / ТЗ | `bb22d34bbd1373f50c051156ef571c07a3725c5d` / `d13e647d1d2be64fbfcd3a6ee318730bbe0c9858` |
| Отчёт Android / ТЗ | `9e4e843b67730c198aa42876749c30f09b58d713` / `289b1e64080f4a9270e0cc942499e58f170c96c0` |

## A. Привязка и входы

Запишите UTC начала. Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. В полной копии Git выполните команды в одной сессии Bash. Сверьте обе части двух отчётов, связанные задания и бандлы. Используйте только новое временное дерево.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=d0762d1cb6b209aec479836b2a49ddade05e1f2d
ref=refs/heads/codex/a31-android-config-20270102
card=docs/handoff/P0-A31-ANDROID-CONFIG-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p0-a31-android-config.bundle
parent=edc4bd82cf21da25e6e7bc75483f3bbfa0567aed
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
sub=58b3281389036fa42a25a8b5f7aa589df1578e8a
old=cf36f302f41e354e34f79e7bc19fec073bdd0abf
prev=bb22d34bbd1373f50c051156ef571c07a3725c5d
prevTask=d13e647d1d2be64fbfcd3a6ee318730bbe0c9858
anReport=9e4e843b67730c198aa42876749c30f09b58d713
anTask=289b1e64080f4a9270e0cc942499e58f170c96c0
pin=$(mktemp -d /var/tmp/xgw-android.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$ref" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p0-a31-android-config-2027-01-02-d0762d1c' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = "32b5c4197cf7a9c327266699bba49cf5497ccd30"
test "$(git rev-parse "$prev^^")" = "$prevTask"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$sub"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-android-offline-20270102' \
    'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/subscription-visibility-no-links-20261231' refs/heads/main refs/heads/integration/proton-ui-20261211 \
    refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-android-offline-20270102' \
    "$android" 'refs/heads/codex/a31-android-20261231' "$sub" 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
while IFS= read -r line; do grep -Fx "$line" "$pin/refs"; done <"$pin/expected"
git show "$task:$bundle" >"$pin/candidate.bundle"
printf '%s  %s\n' f68fe2ac9b27a349757ae06564d77a340d10006ba51a6d081289e7cc6380e87c "$pin/candidate.bundle" | sha256sum --strict -c -
git bundle verify "$pin/candidate.bundle"
test "$(git bundle list-heads "$pin/candidate.bundle")" = "$code $ref"
git fetch --no-tags "$pin/candidate.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" -eq 4
git diff --exit-code "$parent" "$code" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --name-only "$android" "$code" -- android | cmp - "$input/files"
git diff --name-only "$parent" "$code" -- android | cmp - "$input/files"
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
for key in parent android merge orig base target sub old; do
    printf '%s %s %s\n' "$key" "${!key}" "$(git rev-list --left-right --count "${!key}...$code")"
done >"$pin/ancestry.txt"
printf '%s  %s\n' 679eebd06982ad87b8c48937d75212ca947424ae1ea9ae8bca715cea4f375975 "$pin/ancestry.txt" | sha256sum --strict -c -
cat >"$input/sources.sha256" <<'SOURCES'
281e95a6e7110bc9299892928c75f4542a5b2ff9ab3efff64302373c902beed0  candidate/.gitattributes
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
58060759f0ccdd9a15363c5b293fe987e3e9efbab2fdc0c38d6c946cbd4b5d18  candidate/android/app/src/main/java/net/xgw/android/ConfigCheck.kt
4102f75ebfebd1fb8fc48b3ba27fee84b3ce914d84c2ad7c3dc7948b25160ff8  candidate/android/app/src/main/java/net/xgw/android/Gateway.kt
8628a7291995e76acecab9e441ee323d52bb07f33bf221cab7ecfb1cfa7db9b0  candidate/android/app/src/main/java/net/xgw/android/Keys.kt
f33f67b1050b27e6359487a9fc40d8bbf3fde4d6b00087c2212129505d38c6e4  candidate/android/app/src/main/java/net/xgw/android/MainActivity.kt
c4346372949544d1c18f6d4c052060b98e7e27c65e9686e80495f23dbd9204a4  candidate/android/app/src/main/java/net/xgw/android/Native.kt
913fb4f152820ce03aefc339b2a659926fa8bfda658085fd1ece543c51d063e0  candidate/android/app/src/main/java/net/xgw/android/PanelPolicy.kt
c483b64903b7d325f7aedf54c90b2ed76bb257a54a628b8486351531c5ca4a02  candidate/android/app/src/main/java/net/xgw/android/PhoneXray.kt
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
f22f26c0ffd1645089a647ae340fa6519849c5cd28259ebdebb08900748441e9  candidate/android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
78cc4aef38c844ae7d366571e787b43eec4e3b51f60197592c48e22011834f29  candidate/android/app/src/test/java/net/xgw/android/PanelPolicyTest.kt
a4889c385deea40bebbf1dab8113bcd4e77bb4310bb5f94cee5e6338230bd742  candidate/android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
9c26c2bafb885ef92219262942249e8e6ce254667ba858217bb401602ab5a555  candidate/android/build.gradle.kts
193121517ebdcda2676f8bb1bba29a0cae7a3010ddae8836a975588e62d678b6  candidate/android/gradle.properties
497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7  candidate/android/gradle/wrapper/gradle-wrapper.jar
89b54da75e87d66cb11575d073592378ed01658c340ad0b8621b7fcc22b9d37c  candidate/android/gradle/wrapper/gradle-wrapper.properties
a5a5c199ba02189ae8c46a334223371a20599d9c298ef65e7540ede4a3f72d59  candidate/android/gradlew
59328c7a17f673b1a63040bfb380a0c749e5d6df3406f7f18641060314cd9aa1  candidate/android/gradlew.bat
16c10c2663bdcc16476a3c0de5ad19ffdb7efb43a968f975b2285b65f1047705  candidate/android/settings.gradle.kts
a62c26be4e0568f4349030167125b1535e2cc016f29ac8a8056ef5c390dbec17  candidate/android/verify_apk_update.py
70533600adfc5715e74cd42d4d9ce06940699d7db0271fc2aedb085d56b4a55e  candidate/docs/helpers/android_offline_inputs.py
1867a0707c3da0d6a108208506f8b8efc0d25481eac13f8f1a1180d20c1e9ebd  candidate/tests/test_android_offline_inputs.py
42d46c64f84bc2905f840ac925c3b250c00a62ae24bfbf1d4addb75ec31b7c8d  candidate/tests/test_appapi.py
d215d7dc0a99defbd8750c444dbb5f4635a39e62ade5955b7f12bea8c0896c6c  candidate/tests/test_panel_reads_web.cjs
06527d914a70437849911c3b6bcf2952e892008313d4cc20d6bc5e971ebca4f1  candidate/tests/test_verify_apk_update.py
9e81a1cb2e9cf0554e3ab6e60764539704b8da481b698909ca67d1dfa038ea93  evidence/prev/docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.md
5b99b359ede4f929b99304803024e9c001bb674ce317464051104f75fe490619  evidence/prev/docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.json
2581a2d212c7977aedab1b0e318340d96d8cda861b77a1c1af8345a6dbf25fe6  evidence/prev/docs/handoff/P0-A31-ANDROID-OFFLINE-THINKCENTRE-2027-01-02.md
5d9f83cef61f69cea1555902a65731bcaee0f502df7566f554cce23299197dbf  evidence/prev/docs/handoff/artifacts/xgw-p0-a31-android-offline.bundle
7d1bf249b416771ee2e61d49a735acc251e4fc7663f6b5a198cf1c5d9ed76dcf  evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.md
55c2deb6c5c6832f4df12af0f383236ab0b9b603afcf8ade72ba0123feeca8af  evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.json
921cbe9d9ca4660a8b3d45731761ef5f75ba2e7f96920d98f7ce68df6404369d  evidence/an/docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md
34151bccdd8ef272c97417930eab13881dab2067c0598831040467618c257fdd  evidence/an/docs/handoff/artifacts/xgw-p0-a31-android.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
ebe2bdbbcb031a1599026833c3b8231854162ebc4d0a518eddca20c886c4ec5c  candidate.tar
d5e628d69212d0b3fff31ddd909a1c1823e86ba0f5ea9938dd447ec6a47929fc  files
INPUTS
printf '%s  %s\n' 7eb9025de8b427cda7423b2bb302ae9141fbd0550d457564a14bde942b239759 "$input/sources.sha256" \
    b4aea6aac8886c6fbe2431568d9c36ac5975b5473c4379d41ce313e39cf9c33b "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" -eq 55
test "$(wc -l <"$input/inputs.sha256")" -eq 2
while read -r hash file; do
    case "$file" in
        candidate/*) item="$code:${file#candidate/}" ;;
        evidence/prev/docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.md) item="$prev:docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.md" ;;
        evidence/prev/docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.json) item="$prev:docs/reports/p0-a31-android-offline-2027-01-02-edc4bd82.json" ;;
        evidence/prev/docs/handoff/P0-A31-ANDROID-OFFLINE-THINKCENTRE-2027-01-02.md) item="$prevTask:docs/handoff/P0-A31-ANDROID-OFFLINE-THINKCENTRE-2027-01-02.md" ;;
        evidence/prev/docs/handoff/artifacts/xgw-p0-a31-android-offline.bundle) item="$prevTask:docs/handoff/artifacts/xgw-p0-a31-android-offline.bundle" ;;
        evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.md) item="$anReport:docs/reports/p0-a31-android-2026-12-31-7e48111c.md" ;;
        evidence/an/docs/reports/p0-a31-android-2026-12-31-7e48111c.json) item="$anReport:docs/reports/p0-a31-android-2026-12-31-7e48111c.json" ;;
        evidence/an/docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md) item="$anTask:docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md" ;;
        evidence/an/docs/handoff/artifacts/xgw-p0-a31-android.bundle) item="$anTask:docs/handoff/artifacts/xgw-p0-a31-android.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
(cd "$input" && sha256sum --strict -c inputs.sha256)
head -n 47 "$input/sources.sha256" | sed 's/^59328c7a17f673b1a63040bfb380a0c749e5d6df3406f7f18641060314cd9aa1  candidate\/android\/gradlew.bat$/d539676c48b596afda64c963ec8f7ee56c7b3fe7e3b81d1dbe2d1a1e3dd9e9f8  candidate\/android\/gradlew.bat/' >"$input/guest.sha256"
printf '%s  %s\n' beacfa582d25e0961daf236c293c27361de54a2e05ff455b455ce14fb6aa5db1 "$input/guest.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/guest.sha256")" -eq 47
test "$(find "$input" -maxdepth 1 -type f | wc -l)" -eq 5
~~~

В предыдущем ТЗ ведомость Git использовалась и для распакованного архива. Для `gradlew.bat` Git хранит LF, а `git archive` по `.gitattributes` выдаёт CRLF. Теперь сверяйте Git по `sources.sha256`, распакованные файлы по `guest.sha256`. Для этого одного файла в Git ожидаются 2766 байт и SHA-256 `59328c7a17f673b1a63040bfb380a0c749e5d6df3406f7f18641060314cd9aa1`, в госте 2848 байт и SHA-256 `d539676c48b596afda64c963ec8f7ee56c7b3fe7e3b81d1dbe2d1a1e3dd9e9f8`. Оба хеша обязательны. Не меняйте файл. Передайте пять файлов из input на носителе только для чтения. Сохраните ancestry.txt и сведения Git отдельно. Используйте отдельные носители инструментов и результатов.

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
pin=$(mktemp -d /var/tmp/xgw-android-config.XXXXXXXX)
out="$pin/out"
mkdir -m 700 "$out" "$pin"/{home,tmp,runtime,root,candidate}
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
unset JAVA_TOOL_OPTIONS JDK_JAVA_OPTIONS GRADLE_OPTS
printf '%s  %s\n' 7eb9025de8b427cda7423b2bb302ae9141fbd0550d457564a14bde942b239759 "$input/sources.sha256" \
    b4aea6aac8886c6fbe2431568d9c36ac5975b5473c4379d41ce313e39cf9c33b "$input/inputs.sha256" \
    beacfa582d25e0961daf236c293c27361de54a2e05ff455b455ce14fb6aa5db1 "$input/guest.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
(cd "$pin" && sha256sum --strict -c "$input/guest.sha256") >"$out/guest-check.log"
test "$(wc -l <"$out/guest-check.log")" -eq 47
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
printf '%s\n' 'GUEST=PASS FILES=47' 'LINKAGE=PASS' >"$out/summary"
~~~

В LINKAGE проверьте по исходникам, что `PhoneXray.save` передаёт в проверку временный файл, а метаданные записывает только после успешной замены. В `XgwVpn` проверьте вызов `shutdown` из `onRevoke`, закрытие TUN через `use`, защиту устаревших уведомлений и отсутствие ожидания процесса на главном потоке. Укажите, что это проверка исходников. При отсутствии JVM переходите к D.

## C. Проверка изменённых классов

Укажите версии средств, время и коды возврата. Проверьте целостность JDK перед запуском. Для проверки используйте только классы из распакованного кандидата. При первом отказе сохраните диагностику. При ошибке компиляции не запускайте старый JAR.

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
if phase KOTLIN "$KOTLINC" "$main"/{ConfigCheck,VpnSession,PanelPolicy}.kt \
    "$unit"/{ConfigCheck,VpnSession,PanelPolicy}Test.kt -cp "$JUNIT4:$HAMCREST" \
    -include-runtime -d "$pin/unit.jar"; then
    phase JVM_LOCAL "$JAVA_HOME/bin/java" -Djava.io.tmpdir="$pin/tmp" \
        -cp "$pin/unit.jar:$JUNIT4:$HAMCREST" org.junit.runner.JUnitCore \
        net.xgw.android.{ConfigCheck,VpnSession,PanelPolicy}Test || :
fi
~~~

Проверьте 18 уникальных случаев, ConfigCheckTest 10, VpnSessionTest 5 и PanelPolicyTest 3. Сверьте названия методов с исходниками. Для нового блока укажите отдельно шесть сценариев сохранения файла и один сценарий отказа повторного запуска. Достаточно одного полного прогона. При ненулевом коде укажите первый сбой и остальные результаты.

| Критерий | Что подтвердить |
|---|---|
| Замена | `replacesOnlyTheValidatedFile` проверяет новый текст и наличие прежнего файла во время валидации. После успеха остаётся один новый config.json. |
| Отказы | `rejectedConfigKeepsPreviousFile`, `timeoutKeepsPreviousFile`, `interruptionKeepsPreviousFile` сохраняют прежнее содержимое. После прерывания восстановлен флаг. |
| Ошибки файлов | `startFailureCleansTemporaryFile` сохраняет прежний конфиг при исключении. `failedRenameCleansTemporaryFile` сохраняет каталог на месте цели. В обоих случаях удалён временный файл. |
| Повторный запуск | `refusesAnotherStartWhileTheOldWorkerStillOwnsResources` подтверждает отказ до освобождения ресурсов старым потоком. |
| Регрессия | 11 прежних тестов проходят, включая остановку дочернего процесса, ограничение диагностики, STOP/START, поздний pid, RELOAD и два разрешённых запроса панели. |

## D. Выходы

Сохраните только обезличенные данные. Для каждой фазы запишите статус, фактический код возврата и причину. Добавьте в `$out/summary` фактическое число случаев по классам, итоги JVM_LOCAL и LINKAGE. Логи храните локально. Для результатов используйте обычные файлы в новом каталоге, отдельном от `lost+found`.

~~~bash
deliver="$result/android-config"
mkdir -m 700 "$deliver"
cp "$out/summary" "$deliver/summary"
if [[ -f "$out/phases" ]]; then cp "$out/phases" "$deliver/phases"; fi
(cd "$out" && find . -maxdepth 1 -name '*.log' -type f -print0 | \
    LC_ALL=C sort -z | xargs -0 -r sha256sum) >"$deliver/logs.sha256"
(cd "$deliver" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$deliver" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

Выключите VM, сверьте хеш образа, состояние диска и ведомости после переноса. Укажите UTC, причину любого отказа, результаты независимых фаз. PASS относится к этому блоку при совпадении привязок, 47/47 файлов, LINKAGE, 18/18 тестах без пропусков и штатном завершении. FAIL для воспроизводимого дефекта. BLOCKED для недоступного инструмента. При нарушении целостности остановитесь. Не переносите в отчёт данные устройств, конфигурации, пользовательские пути, необработанные логи и JAR.

**Один отчёт.** Опубликуйте `docs/reports/p0-a31-android-config-2027-01-02-d0762d1c.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, android, merge, orig, sub, base, target, old, bundle_ref, bundle_sha256, previous_report, previous_task, android_report, android_task и SHA-256 обеих частей отчётов, заданий и бандлов. Включите четыре пути, восемь строк ancestry и SHA-256 ancestry.txt, оба входа, три ведомости и число строк. В JSON укажите inputs.files, inputs.sources_sha256, inputs.inputs_sha256, inputs.guest_sha256, changed_files, ancestry.content, ancestry.sha256, toolchain, tests, phases, outcomes, criteria, artifact_hashes, shutdown. Для `gradlew.bat` укажите оба хеша и размеры. Приведите SHA-256 каждого выхода, содержимое SHA256SUMS, logs.sha256 и SHA256SUMS.sha256. Укажите результаты PIN, SOURCES, INPUTS, GUEST, LINKAGE, JAVA, KOTLIN_VERSION, KOTLIN, JVM_LOCAL, SHUTDOWN и OVERALL. Для отсутствующих значений укажите null.

Для прежних фаз зафиксируйте ссылку на `bb22d34bbd1373f50c051156ef571c07a3725c5d`. На родителе INVENTORY 20/20, CONTRACTS 18 APK + 60 appapi, XRAY 1/1 отдельно, PANEL и WEB_READS 52/52. Укажите `GRADLE=BLOCKED`, `APK=BLOCKED`, `LINT=BLOCKED` по предыдущему отчёту. Сборка приложения и проверка на телефоне остаются открытыми. Укажите `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
