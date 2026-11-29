# ThinkCentre · P1 · подпись Android APK

Проверить `718e0b02eca6e6e833d0c848d9146b196efe1dfa` на ThinkCentre с Ubuntu 24.04 LTS. Release APK подписывается явно заданным keystore вне репозитория. Перед упаковкой Gradle проверяет наличие конфигурации, ключа и ожидаемого SHA-256 сертификата. Debug сохраняет отдельный идентификатор net.xgw.android.dev. Это техническая приёмка с одноразовым тестовым ключом. Опубликованные APK, рабочий шлюз и телефоны сохраняются. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/e7773a43b95f5341a512d3056d026fbd5d481283/docs/handoff/artifacts/xgw-p1-android-signing.bundle) · [Подпись APK](https://developer.android.com/tools/apksigner)

Flash сама выполняет доступные фазы и публикует обезличенный Markdown-отчёт при любом исходе. Запросить терминал или доступ к Android SDK, если их нет. Нужны JDK с keytool, Android SDK 36, Build Tools 36.0.0, NDK 28.2.13676358, CMake 3.22.1 и доступ к зависимостям Gradle либо подготовленный кэш. Системные пакеты в рамках ТЗ не менять. Ключ владельца для проверок не нужен. Действия на реальном телефоне, публикация APK и удаление приложений выведены в отдельное согласованное окно.

## Подготовка

Выполнять блоки в отдельной Bash-сессии обычной учётной записью из полного клона. ANDROID_HOME указывает на каталог доступного SDK, JAVA_HOME можно задать для выбора установленной JDK. При наличии проверенных архивов Xray заранее задать XGW_TEST_XRAY_DIR. Для подготовленного Gradle-кэша без сети можно задать XGW_GRADLE_OFFLINE=1.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-android.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=718e0b02eca6e6e833d0c848d9146b196efe1dfa
ART=e7773a43b95f5341a512d3056d026fbd5d481283
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-android-signing.bundle" >"$D/code.bundle"
printf '%s  %s\n' '0193c7aa7a3380310b577cc9b0bb778dbe630a75f8658e9b065c9a4f7f5d6952' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D"/{tree,keys,xray,android-user}
trap 'rm -f -- "$D/keys/acceptance.p12"' EXIT
git -C "$REPO" archive "$CODE" android | tar -xf - -C "$D/tree"
cd "$D/tree/android"
sdk=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}
APKSIGNER="$sdk/build-tools/36.0.0/apksigner"
AAPT="$sdk/build-tools/36.0.0/aapt"
unset XGW_ANDROID_KEYSTORE XGW_ANDROID_STORE_PASSWORD XGW_ANDROID_KEY_ALIAS \
    XGW_ANDROID_KEY_PASSWORD XGW_ANDROID_CERT_SHA256
if [[ -x $APKSIGNER && -x $AAPT ]]; then
    "$APKSIGNER" verify --print-certs apk/XGW-android-8.apk >"$D/legacy-cert.log"
    "$AAPT" dump badging apk/XGW-android-8.apk >"$D/legacy-id.log"
    grep -Fx 'Signer #1 certificate SHA-256 digest: 85ad9431d3b1aba3893c8b00a714332c0ecb2a300b5ef43ed8e8dcf62603fa75' \
        "$D/legacy-cert.log"
    grep -q "^package: name='net.xgw.android' versionCode='8'" "$D/legacy-id.log"
    echo LEGACY_CERT=PASS
else
    echo LEGACY_CERT=BLOCKED_APKSIGNER
fi
~~~

## Проверки Gradle и подписи

Если ANDROID_HOME и инструменты недоступны, зафиксировать PREP и исход доступной сверки исторического APK. При доступных инструментах выполнить блок. Отсутствие архивов Xray не мешает проверке правил Gradle.

~~~bash
if [[ -n $sdk && -x $APKSIGNER && -x $AAPT ]] && command -v java >/dev/null &&
    command -v keytool >/dev/null && command -v openssl >/dev/null; then
    export ANDROID_HOME="$sdk"
    export ANDROID_USER_HOME="$D/android-user"
    gradle=(bash ./gradlew --no-daemon --console=plain --project-cache-dir "$D/project-cache")
    if [[ ${XGW_GRADLE_OFFLINE:-0} == 1 ]]; then gradle+=(--offline); fi
    java -version 2>&1 | sed -n '1p'
    task=:app:verifyXgwReleaseSigning
    negative() {
        local case=$1 marker=$2 rc=0
        shift 2
        timeout -k 10s 4m "${gradle[@]}" "$@" "$task" >"$D/$case.log" 2>&1 || rc=$?
        if (( rc != 0 && rc != 124 )) && grep -Fq -- "$marker" "$D/$case.log"; then
            printf '%s=REJECTED rc=%s\n' "$case" "$rc"
        else
            printf '%s=UNEXPECTED_RESULT rc=%s\n' "$case" "$rc"
        fi
    }
    negative MISSING_CONFIG XGW_ANDROID_KEYSTORE --no-configuration-cache
    negative CACHE_ENABLED 'нужен --no-configuration-cache' --configuration-cache
    negative INJECTED_SIGNING 'вместо android.injected.signing.*' --no-configuration-cache \
        -Pandroid.injected.signing.key.alias=fixture
    for target in assembleRelease bundleRelease; do
        graph_rc=0
        timeout -k 10s 4m "${gradle[@]}" --no-configuration-cache ":app:$target" --dry-run \
            >"$D/$target.graph.log" 2>&1 || graph_rc=$?
        if (( graph_rc == 0 )) && grep -Fq "$task" "$D/$target.graph.log"; then
            printf '%s_GATE=PASS\n' "$target"
        else
            printf '%s_GATE=FAIL rc=%s\n' "$target" "$graph_rc"
        fi
    done
    export XGW_ANDROID_KEYSTORE="$D/keys/acceptance.p12"
    export XGW_ANDROID_STORE_PASSWORD
    XGW_ANDROID_STORE_PASSWORD=$(openssl rand -hex 24)
    export XGW_ANDROID_KEY_PASSWORD="$XGW_ANDROID_STORE_PASSWORD"
    export XGW_ANDROID_KEY_ALIAS=xgw-acceptance
    keytool -genkeypair -keystore "$XGW_ANDROID_KEYSTORE" -storetype PKCS12 \
        -storepass:env XGW_ANDROID_STORE_PASSWORD -alias "$XGW_ANDROID_KEY_ALIAS" \
        -keyalg RSA -keysize 2048 -validity 3 -dname 'CN=XGW acceptance only' \
        >"$D/keytool.log" 2>&1
    hash=$(keytool -exportcert -keystore "$XGW_ANDROID_KEYSTORE" \
        -storepass:env XGW_ANDROID_STORE_PASSWORD -alias "$XGW_ANDROID_KEY_ALIAS" \
        2>>"$D/keytool.log" | sha256sum)
    expected=${hash%% *}
    export XGW_ANDROID_CERT_SHA256
    XGW_ANDROID_CERT_SHA256=$(printf '%064d' 0)
    negative WRONG_CERT 'сертификата ключа XGW release не совпал' --no-configuration-cache
    XGW_ANDROID_CERT_SHA256="$expected"
    preflight=0
    timeout -k 10s 4m "${gradle[@]}" --no-configuration-cache "$task" \
        >"$D/preflight.log" 2>&1 || preflight=$?
    printf 'PREFLIGHT_RC=%s\n' "$preflight"

    xray=${XGW_TEST_XRAY_DIR:-$D/xray}
    assets=0
    for name in Xray-android-arm64-v8a Xray-android-amd64; do
        if [[ $xray == "$D/xray" ]]; then
            mkdir -p "$xray/$name"
            curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
                --max-time 120 --max-filesize 41943040 --output "$xray/$name/$name.zip" \
                "https://github.com/XTLS/Xray-core/releases/download/v26.10.21/$name.zip" \
                >>"$D/xray.log" 2>&1 || assets=1
        fi
        [[ -s $xray/$name/$name.zip ]] || assets=1
    done
    if (( preflight == 0 && assets == 0 )); then
        release_rc=0
        timeout -k 10s 14m "${gradle[@]}" --no-configuration-cache "-Pxgw.xrayDir=$xray" \
            :app:assembleRelease >"$D/release.log" 2>&1 || release_rc=$?
        printf 'RELEASE_RC=%s\n' "$release_rc"
        if (( release_rc == 0 )); then
            apk=app/build/outputs/apk/release/app-release.apk
            if "$APKSIGNER" verify --print-certs "$apk" >"$D/candidate-cert.log" &&
                grep -Fxq "Signer #1 certificate SHA-256 digest: $expected" "$D/candidate-cert.log" &&
                "$AAPT" dump badging "$apk" >"$D/candidate-id.log" &&
                grep -q "^package: name='net.xgw.android'" "$D/candidate-id.log"; then
                echo RELEASE_CERT=PASS
            else
                echo RELEASE_CERT=FAIL
            fi
        fi
    else
        echo RELEASE=NOT_RUN
    fi
    unset XGW_ANDROID_KEYSTORE XGW_ANDROID_STORE_PASSWORD XGW_ANDROID_KEY_PASSWORD \
        XGW_ANDROID_KEY_ALIAS XGW_ANDROID_CERT_SHA256
    if (( assets == 0 )); then
        debug_rc=0
        timeout -k 10s 14m "${gradle[@]}" --no-configuration-cache "-Pxgw.xrayDir=$xray" \
            :app:assembleDebug >"$D/debug.log" 2>&1 || debug_rc=$?
        printf 'DEBUG_RC=%s\n' "$debug_rc"
        if (( debug_rc == 0 )); then
            apk=app/build/outputs/apk/debug/app-debug.apk
            if "$APKSIGNER" verify "$apk" &&
                "$AAPT" dump badging "$apk" >"$D/debug-id.log" &&
                grep -q "^package: name='net.xgw.android.dev'" "$D/debug-id.log"; then
                echo DEBUG_ID=PASS
            else
                echo DEBUG_ID=FAIL
            fi
        fi
    else
        echo DEBUG=NOT_RUN
    fi
    rm -f -- "$D/keys/acceptance.p12"
else
    echo GRADLE=BLOCKED_SDK_OR_JDK
fi
~~~

В отчёте указать SHA задания, кандидата и бандла, версии ОС и инструментов, предыдущий публичный сертификат, исход каждой фазы и первую конкретную ошибку при отказе. Подтвердить ожидаемый отказ без настроек, с кэшем, с параметрами подписи Android Studio и с неверным сертификатом, наличие проверки в графах APK и AAB, сборку release и самостоятельную сборку debug. Для release указать, совпал ли отпечаток с временным сертификатом. При блокере Gradle указать, какой компонент отсутствует и какие фазы выполнены. Отметить, что для проверки обновления на телефоне ещё нужен подтверждённый владельцем прежний ключ либо согласованная миграция. Сырые логи, пароли, пути, APK и keystore оставить приватными. Временный keystore удалить после завершения проверок.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Java, Gradle и Android SDK, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-android-signing.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 Android signing')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
