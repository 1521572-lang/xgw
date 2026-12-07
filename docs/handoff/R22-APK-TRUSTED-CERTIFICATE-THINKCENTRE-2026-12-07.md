# ThinkCentre · R-22 · утверждённый сертификат при проверке обновления APK

Проверить `--expected-cert-sha256` на двух наборах APK, подписанных разными одноразовыми ключами. Совпадающая подпись пары подтверждает совместимость обновления. При явном отпечатке для допуска к выпуску верификатор дополнительно требует соответствия независимо утверждённому сертификату. В прогоне используются только тестовые ключи. Ключ владельца и сохранность данных на телефоне относятся к отдельной приёмке. [Подпись Android](https://developer.android.com/studio/publish/app-signing) · [apksigner](https://developer.android.com/tools/apksigner)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r22-apk-trusted-certificate-2026-12-07-659c60e3` |
| Кандидат | `659c60e359619ac58de62891a1fbc72418aef86c` |
| Родитель и предок бандла | `320c27c1b99e98ce74710b285c9917c915c76639` |
| Ветка бандла | `refs/heads/test/r22-apk-trusted-certificate-20261207` |
| SHA-256 бандла | `d35de12c8ffcf4a1dec49bd0a32bbdd630e72536d91b457104186d5cdeb30dd6` |

## Закрепление и локальные контракты

Продолжайте в одной оболочке Bash от обычного пользователя Ubuntu 24.04 amd64. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest. Все файлы прогона создаются в отдельном каталоге `work`.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=320c27c1b99e98ce74710b285c9917c915c76639
candidate=659c60e359619ac58de62891a1fbc72418aef86c
card=docs/handoff/R22-APK-TRUSTED-CERTIFICATE-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r22.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r22-apk-trusted-certificate.bundle" >"$work/code.bundle"
printf '%s  %s\n' d35de12c8ffcf4a1dec49bd0a32bbdd630e72536d91b457104186d5cdeb30dd6 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r22-apk-trusted-certificate-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD:$PWD/src" \
    "$TEST_PY" -P -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts" --junitxml "$work/contracts.xml" \
    tests/test_verify_apk_update.py || contracts_rc=$?
printf 'R22_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Реальные тестовые APK

Нужны Android SDK Build Tools 36.0.0, Platform 36, `apkanalyzer`, `keytool` и OpenSSL. Ожидаемые отпечатки вычисляются из экспортированных публичных сертификатов до подписания APK. Подготовьте оба ключа в закрытом каталоге прогона. Пароли используются через окружение. [Предыдущая приёмка APK](https://github.com/1521572-lang/xgw/blob/faf68f3c0a47bb39eb7a71676ddab6a56e8948e0/docs/reports/2026-11-29T214008Z_p1-android-update-preflight.md)

~~~bash
sdk=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}
[[ "$sdk" = /* ]]
aapt="$sdk/build-tools/36.0.0/aapt2"
sign="$sdk/build-tools/36.0.0/apksigner"
analyze=${XGW_TEST_APKANALYZER:-$sdk/cmdline-tools/latest/bin/apkanalyzer}
jar="$sdk/platforms/android-36/android.jar"
[[ -x "$aapt" && -x "$sign" && -x "$analyze" && -r "$jar" ]]
command -v keytool >/dev/null
command -v openssl >/dev/null
mkdir "$work/keys" "$work/apks"
cleanup_keys() {
    "$TEST_PY" -I -B -c 'from pathlib import Path; import sys
keys = Path(sys.argv[1])
for path in keys.glob("*.p12"):
    path.unlink()
assert not list(keys.glob("*.p12"))' "$work/keys"
    unset XGW_TEST_KEY_PASSWORD XGW_ANDROID_KEYSTORE XGW_ANDROID_STORE_PASSWORD \
        XGW_ANDROID_KEY_PASSWORD XGW_ANDROID_KEY_ALIAS XGW_ANDROID_CERT_SHA256
    printf 'CLEANUP=PASS\n'
}
trap cleanup_keys EXIT
XGW_TEST_KEY_PASSWORD=$(openssl rand -hex 24)
export XGW_TEST_KEY_PASSWORD
for key in alpha beta; do
    keytool -genkeypair -keystore "$work/keys/$key.p12" -storetype PKCS12 \
        -storepass:env XGW_TEST_KEY_PASSWORD -alias fixture -keyalg RSA -keysize 2048 \
        -validity 3 -dname "CN=XGW $key fixture" >>"$work/keys.log" 2>&1
    keytool -exportcert -keystore "$work/keys/$key.p12" -storetype PKCS12 \
        -storepass:env XGW_TEST_KEY_PASSWORD -alias fixture -file "$work/keys/$key.der" \
        >>"$work/keys.log" 2>&1
done
trusted=$(sha256sum "$work/keys/alpha.der" | awk '{print $1}')
other=$(sha256sum "$work/keys/beta.der" | awk '{print $1}')
test "$trusted" != "$other"

fixture() {
    local name=$1 version=$2 key=$3
    cat >"$work/apks/$name.xml" <<MANIFEST
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="net.xgw.android"
          android:versionCode="$version" android:versionName="fixture">
    <uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36" />
    <application android:label="XGW fixture" />
</manifest>
MANIFEST
    "$aapt" link -I "$jar" --manifest "$work/apks/$name.xml" -o "$work/apks/$name-unsigned.apk"
    "$sign" sign --ks "$work/keys/$key.p12" --ks-key-alias fixture \
        --ks-pass env:XGW_TEST_KEY_PASSWORD --key-pass env:XGW_TEST_KEY_PASSWORD \
        --out "$work/apks/$name.apk" "$work/apks/$name-unsigned.apk"
}

expect() {
    local outcome=$1 expected_rc=$2 marker=$3 rc=0
    shift 3
    "$TEST_PY" -I -B "$work/source/android/verify_apk_update.py" \
        --apksigner "$sign" --apkanalyzer "$analyze" "$@" \
        >"$work/$outcome.log" 2>&1 || rc=$?
    if [[ "$rc" = "$expected_rc" ]] && grep -Fq "$marker" "$work/$outcome.log"; then
        printf '%s=PASS rc=%s\n' "$outcome" "$rc"
    else
        printf '%s=FAIL rc=%s\n' "$outcome" "$rc"
        return 1
    fi
}

fixture alpha-old 8 alpha
fixture alpha-new 9 alpha
fixture beta-old 8 beta
fixture beta-new 9 beta
sdk_rc=0
expect PINNED_MATCH 0 'expected_cert=matched' \
    "$work/apks/alpha-old.apk" "$work/apks/alpha-new.apk" --expected-cert-sha256 "$trusted" || sdk_rc=1
expect MATCH_WITHOUT_PIN 0 'APK_UPDATE=PASS' \
    "$work/apks/beta-old.apk" "$work/apks/beta-new.apk" || sdk_rc=1
expect UNAPPROVED_PAIR 1 'APK_UPDATE=REFUSED EXPECTED_CERTIFICATE' \
    "$work/apks/beta-old.apk" "$work/apks/beta-new.apk" --expected-cert-sha256 "$trusted" || sdk_rc=1
expect MIXED_SIGNERS 1 'APK_UPDATE=REFUSED CERTIFICATE' \
    "$work/apks/alpha-old.apk" "$work/apks/beta-new.apk" --expected-cert-sha256 "$trusted" || sdk_rc=1
expect BAD_DIGEST 2 'APK_UPDATE=ERROR' \
    "$work/apks/alpha-old.apk" "$work/apks/alpha-new.apk" --expected-cert-sha256 invalid || sdk_rc=1
expect SAME_VERSION 1 'APK_UPDATE=REFUSED VERSION_CODE' \
    "$work/apks/alpha-old.apk" "$work/apks/alpha-old.apk" --expected-cert-sha256 "$trusted" || sdk_rc=1
printf 'R22_APK RC=%s\n' "$sdk_rc"
~~~

## Полная release-сборка

Для полной сборки нужны ранее подготовленные Gradle, AGP, NDK и CMake, а также проверенные Android-архивы Xray 26.11.9 для двух ABI. Укажите `XGW_TEST_XRAY_DIR` абсолютным путём к этому каталогу. При недоступном SDK, кеше Gradle или архивах отметьте `R22_RELEASE=BLOCKED` и сохраните итоги доступных фаз.

~~~bash
xray_dir=${XGW_TEST_XRAY_DIR:?Укажите каталог проверенных Android-архивов Xray}
[[ "$xray_dir" = /* && -d "$xray_dir" ]]
test -d "$sdk/ndk/28.2.13676358"
test -d "$sdk/cmake/3.22.1"
export ANDROID_HOME="$sdk"
export XGW_ANDROID_KEYSTORE="$work/keys/alpha.p12" XGW_ANDROID_KEY_ALIAS=fixture
export XGW_ANDROID_STORE_PASSWORD="$XGW_TEST_KEY_PASSWORD"
export XGW_ANDROID_KEY_PASSWORD="$XGW_TEST_KEY_PASSWORD" XGW_ANDROID_CERT_SHA256="$trusted"
(
    cd "$work/source/android"
    timeout --signal=INT --kill-after=60s 1500s bash ./gradlew --offline --no-daemon \
        --no-configuration-cache --console=plain --project-cache-dir "$work/gradle-project" \
        -Pxgw.xrayDir="$xray_dir" -Pxgw.versionCode=10 :app:verifyXgwReleaseSigning :app:assembleRelease
) >"$work/gradle.log" 2>&1
release="$work/source/android/app/build/outputs/apk/release/app-release.apk"
expect RELEASE_PINNED 0 'versionCode=8->10 expected_cert=matched' \
    "$work/apks/alpha-old.apk" "$release" --expected-cert-sha256 "$trusted"
expect RELEASE_WRONG_PIN 1 'APK_UPDATE=REFUSED EXPECTED_CERTIFICATE' \
    "$work/apks/alpha-old.apk" "$release" --expected-cert-sha256 "$other"
printf 'R22_RELEASE=PASS\n'
cleanup_keys
trap - EXIT
~~~

Опубликуйте `<UTC>_r22-apk-trusted-certificate.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `R22_CONTRACTS`, `R22_APK`, `R22_RELEASE`, `CLEANUP`, коды шести проверок APK, версии инструментов и первую ошибку. Пароли, ключи и журналы сборки не включайте в отчёт.
