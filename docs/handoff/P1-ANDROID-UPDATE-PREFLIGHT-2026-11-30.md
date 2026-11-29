# ThinkCentre · P1 · проверка обновления APK до установки

Проверить `1c16d17019a4533b82dfda8c5a537d8ae8df7006` на ThinkCentre с Ubuntu 24.04 LTS amd64. Один проход охватывает контракты Android API, пары действительных APK с одноразовыми ключами и полную сборку release с повышенным номером версии при доступном SDK. Телефон и рабочий ключ в этом задании не используются. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/c32bc618eb5d66b1034c167fb5bc37a9dc015337/docs/handoff/artifacts/xgw-p1-android-update-preflight.bundle) · [Принятая проверка подписи](https://github.com/1521572-lang/xgw/blob/da0ff5159cc09bc5f82de0140617fdfdb9bf5b37/docs/reports/2026-11-29T161453Z_p1-android-signing.md)

Flash сама выполняет доступные фазы, запрашивает терминал или доступ к пользовательскому SDK при необходимости и публикует один обезличенный отчёт при любом исходе. Использовать отдельный приватный каталог, обычную учётную запись, JDK и Android SDK. Установку на телефон, публикацию APK и использование рабочего ключа выполнять только по отдельному заданию.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-android-update.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=1c16d17019a4533b82dfda8c5a537d8ae8df7006
ART=c32bc618eb5d66b1034c167fb5bc37a9dc015337
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-android-update-preflight.bundle" >"$D/code.bundle"
printf '%s  %s\n' 'eafbf75352cbc7e90ff986faf4642b0d49a720a74033c297bdf1cb95492023b3' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir -p "$D"/{tree,home,keys,apks,xray,android-user}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local unit info
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1

contracts=0
env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_verify_apk_update.py tests/test_appapi.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 14 "$D/contracts.log"
~~~

## Сверка на подписанных APK

Использовать Android SDK из предыдущей проверки. При нестандартной раскладке задать XGW_TEST_APKANALYZER абсолютным путём к cmdline-tools. Для сборки тестовых APK нужны Build Tools 36.0.0, Platform 36 и JDK с keytool. Один ключ подписывает прежний и совместимый APK. Второй ключ нужен для отрицательного сценария. Ключи создаются в закрытом каталоге и удаляются после проверки.

~~~bash
sdk=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}
AAPT2="$sdk/build-tools/36.0.0/aapt2"
SIGN="$sdk/build-tools/36.0.0/apksigner"
ANALYZE=${XGW_TEST_APKANALYZER:-$sdk/cmdline-tools/latest/bin/apkanalyzer}
JAR="$sdk/platforms/android-36/android.jar"
if [[ ! -x $ANALYZE ]]; then ANALYZE=$(command -v apkanalyzer || true); fi
sdk_ready=0
if [[ -n $sdk && -x $AAPT2 && -x $SIGN && -x $ANALYZE && -r $JAR ]] &&
    command -v keytool >/dev/null && command -v openssl >/dev/null; then
    sdk_ready=1
fi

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

compare() {
    local outcome=$1 base_file=$2 candidate_file=$3 expected_rc=$4 marker=$5 rc=0
    "$PY" -I -B android/verify_apk_update.py --apksigner "$SIGN" --apkanalyzer "$ANALYZE" \
        "$base_file" "$candidate_file" >"$D/$outcome.log" 2>&1 || rc=$?
    if [[ $rc == "$expected_rc" ]] && grep -F "$marker" "$D/$outcome.log"; then
        printf '%s=PASS rc=%s\n' "$outcome" "$rc"
    else
        printf '%s=FAIL rc=%s\n' "$outcome" "$rc"
        tail -n 4 "$D/$outcome.log"
    fi
}

fixtures_ready=0
if (( sdk_ready )); then
    export XGW_TEST_KEY_PASSWORD
    XGW_TEST_KEY_PASSWORD=$(openssl rand -hex 24)
    if (
        for key in alfa beta; do
            keytool -genkeypair -keystore "$D/keys/$key.p12" -storetype PKCS12 \
                -storepass:env XGW_TEST_KEY_PASSWORD -alias fixture -keyalg RSA -keysize 2048 \
                -validity 3 -dname "CN=XGW $key acceptance only" || exit 1
        done
        fixture old net.xgw.android 8 alfa &&
        fixture new net.xgw.android 9 alfa &&
        fixture lower net.xgw.android 7 alfa &&
        fixture foreign net.xgw.android 9 beta &&
        fixture debug net.xgw.android.dev 9 alfa
    ) >"$D/fixtures.log" 2>&1; then
        fixtures_ready=1
        base_apk="$D/apks/old.apk"
        compare SAME_KEY "$base_apk" "$D/apks/new.apk" 0 'APK_UPDATE=PASS'
        compare SAME_VERSION "$base_apk" "$base_apk" 1 'APK_UPDATE=REFUSED VERSION_CODE'
        compare LOWER_VERSION "$base_apk" "$D/apks/lower.apk" 1 'APK_UPDATE=REFUSED VERSION_CODE'
        compare DIFFERENT_KEY "$base_apk" "$D/apks/foreign.apk" 1 'APK_UPDATE=REFUSED CERTIFICATE'
        compare DEBUG_PACKAGE "$base_apk" "$D/apks/debug.apk" 1 'APK_UPDATE=REFUSED PACKAGE'
        compare UNSIGNED "$base_apk" "$D/apks/new-unsigned.apk" 2 'APK_UPDATE=ERROR'
        compare HISTORICAL android/apk/XGW-android-8.apk "$D/apks/new.apk" 1 \
            'APK_UPDATE=REFUSED CERTIFICATE'
    else
        echo FIXTURES=FAIL
    fi
else
    echo FIXTURES=BLOCKED_SDK_OR_JDK
fi
~~~

## Полная сборка с новым versionCode

Использовать пользовательский SDK, NDK 28.2.13676358, CMake 3.22.1 и Xray-архивы для Android 26.10.21. Путь к ранее проверенным архивам можно задать через XGW_TEST_XRAY_DIR. Учитывать время холодной конфигурации Gradle. Полный APK проверяется вместе с прежним тестовым APK и с исторической сборкой. Опубликованные файлы не заменяются.

~~~bash
if (( fixtures_ready )) && [[ -d $sdk/ndk/28.2.13676358 && -d $sdk/cmake/3.22.1 ]]; then
    export ANDROID_HOME="$sdk" ANDROID_USER_HOME="$D/android-user"
    gradle=(bash ./gradlew --no-daemon --no-configuration-cache --console=plain
            --project-cache-dir "$D/project-cache")
    export XGW_ANDROID_KEYSTORE="$D/keys/alfa.p12"
    export XGW_ANDROID_STORE_PASSWORD="$XGW_TEST_KEY_PASSWORD"
    export XGW_ANDROID_KEY_PASSWORD="$XGW_TEST_KEY_PASSWORD"
    export XGW_ANDROID_KEY_ALIAS=fixture
    hash=$(keytool -exportcert -keystore "$XGW_ANDROID_KEYSTORE" -alias fixture \
        -storepass:env XGW_TEST_KEY_PASSWORD 2>"$D/cert.log" | sha256sum)
    export XGW_ANDROID_CERT_SHA256=${hash%% *}

    invalid=0
    (cd android && timeout -k 10s 12m "${gradle[@]}" -Pxgw.versionCode=0 :app:help) \
        >"$D/invalid-version.log" 2>&1 || invalid=$?
    if (( invalid != 0 )) && grep -Fq 'xgw.versionCode должен быть целым числом' \
            "$D/invalid-version.log"; then
        printf 'INVALID_VERSION=PASS rc=%s\n' "$invalid"
    else
        printf 'INVALID_VERSION not confirmed rc=%s\n' "$invalid"
    fi

    xray=${XGW_TEST_XRAY_DIR:-$D/xray}
    assets=0
    for name in Xray-android-arm64-v8a Xray-android-amd64; do
        if [[ $xray == "$D/xray" ]]; then
            mkdir -p "$xray/$name"
            curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
                --max-time 180 --retry 1 --retry-max-time 365 --max-filesize 41943040 \
                --output "$xray/$name/$name.zip" \
                "https://github.com/XTLS/Xray-core/releases/download/v26.10.21/$name.zip" \
                >>"$D/xray.log" 2>&1 || assets=1
        fi
        [[ -s $xray/$name/$name.zip ]] || assets=1
    done
    if (( assets == 0 )); then
        build=0
        (cd android && timeout -k 10s 24m "${gradle[@]}" -Pxgw.versionCode=9 \
            "-Pxgw.xrayDir=$xray" :app:assembleRelease) >"$D/release.log" 2>&1 || build=$?
        printf 'RELEASE_RC=%s\n' "$build"
        if (( build == 0 )); then
            apk=android/app/build/outputs/apk/release/app-release.apk
            compare GRADLE_UPDATE "$base_apk" "$apk" 0 'versionCode=8->9'
            compare GRADLE_HISTORICAL android/apk/XGW-android-8.apk "$apk" 1 \
                'APK_UPDATE=REFUSED CERTIFICATE'
        fi
    else
        echo RELEASE=BLOCKED_XRAY_ARCHIVES
    fi
else
    echo RELEASE=BLOCKED_TOOLCHAIN_OR_FIXTURES
fi
cleanup_keys
if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP / CONTRACTS | Кандидат, SHA бандла, Ubuntu, Python, pytest, JDK, Gradle и SDK. Коды, длительность и passed/failed/skipped. |
| FIXTURES | Код и причина для всех семи пар, включая прежний APK со штатным историческим сертификатом. |
| RELEASE | Исход xgw.versionCode=0, сборки xgw.versionCode=9 и сравнения с обеими старыми сборками. При недоступной фазе указать первую точную причину и завершить доступные. |
| HOST_FIELDS | Сверка полей до и после, очистка одноразовых keystore. |

Публиковать только агрегаты. Ключи, пароли, APK и сырые логи оставить вне отчёта. Допуск реального обновления и сохранность данных на телефоне подтверждаются отдельным тестом с ключом владельца.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и GitHub CLI, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-android-update-preflight.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 Android APK update preflight')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
