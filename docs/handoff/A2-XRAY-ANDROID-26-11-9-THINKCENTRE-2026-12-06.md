# ThinkCentre · A2 · Xray-core 26.11.9 в Android

DeepSeek Harness выполняет один изолированный проход на ThinkCentre с Ubuntu 24.04 LTS. Кандидат закрепляет Android-архивы Xray-core 26.11.9 и отслеживает их содержимое во входах Gradle. Для проверки используйте временные каталоги и одноразовую подпись. Телефон, рабочий ключ и установленный шлюз находятся вне этого задания.

| Поле | Закреплённое значение |
|---|---|
| ID | `p0-a2-xray-android-26-11-9-2026-12-06-eaf3ba65` |
| Кандидат | `eaf3ba658036213b61b8e0f0b1b290e75eb46bc3` |
| Родитель для сравнения APK | `d2ae40ee693a1675ce197a88b6965157c5a45d1f` |
| Ветка бандла | `refs/heads/test/a2-xray-android-26-11-9-20261206` |
| SHA-256 бандла | `7ee9f379474cd5658bbc0cb05652149f9a1ede321d1a99297cccf8ec5fd51e1a` |
| SHA-256 Android arm64 | `edcefc25b9b3195b11e18624c8269a969d6aabc39c6298a9a5ab29de15d46f3b` |
| SHA-256 Android amd64 | `48c266cdb9660dade968814e2f91d84e6aff534b7c3762ca3e385fb8aa475bd8` |

[Бандл кандидата](./artifacts/xgw-a2-xray-android-26-11-9.bundle) · [Релиз поставщика](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9)

## A. Закрепление

Задайте `TASK_SHA` из опубликованной ссылки на ТЗ. Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a2-android.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-a2-xray-android-26-11-9.bundle" >"$work/code.bundle"
printf '%s  %s\n' 7ee9f379474cd5658bbc0cb05652149f9a1ede321d1a99297cccf8ec5fd51e1a \
    "$work/code.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/a2-xray-android-26-11-9-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = eaf3ba658036213b61b8e0f0b1b290e75eb46bc3
test "$(git -C "$work/git" rev-parse "$sha^")" = d2ae40ee693a1675ce197a88b6965157c5a45d1f
mkdir "$work/previous" "$work/candidate"
git -C "$work/git" archive "$sha^" android | tar -xf - -C "$work/previous"
git -C "$work/git" archive "$sha" android | tar -xf - -C "$work/candidate"
~~~

## B. Архивы и debug APK

Получите `Xray-android-arm64-v8a.zip` и `Xray-android-amd64.zip` из релиза 26.11.9. Сверьте SHA-256. В каталоге для `-Pxgw.xrayDir` используйте раскладку `<имя без .zip>/<имя>.zip`. Для предыдущего дерева используйте архивы 26.10.21 с хэшами из его `app/build.gradle.kts`.

Примените Android SDK с Platform 36, Build Tools 36.0.0 и NDK из `app/build.gradle.kts`. Из каталога `$work/candidate/android` соберите `./gradlew --no-configuration-cache "-Pxgw.xrayDir=$work/xray-new" :app:assembleDebug`. В APK проверьте ID `net.xgw.android.dev`, ровно два `libxray.so` с ELF ABI arm64-v8a и x86_64 и наличие `assets/xray/geoip.dat` и `assets/xray/geosite.dat`. Для проверки происхождения сравните библиотеки с выходом штатного NDK `llvm-strip --strip-unneeded` для проверенных архивов, а геоданные — напрямую.

В приватной копии одного из новых архивов добавьте байт после успешной сборки и оставьте его путь тем же. Запустите `./gradlew --no-configuration-cache "-Pxgw.xrayDir=$work/xray-new" :app:unpackXrayLibs` без `--rerun-tasks`. Ожидается отказ по SHA-256. Верните проверенные байты и повторите сборку.

## C. Совместимость release APK

Соберите release APK предыдущего и нового дерева одной одноразовой подписью, с `versionCode` 8 и 9 соответственно. Для обоих используйте `--no-configuration-cache`, отдельные пути к соответствующим архивам и `-Pxgw.versionCode=8` или `9`. Одноразовый PKCS#12, отпечаток и переменные `XGW_ANDROID_*` подготовьте по разделу сборки из закреплённого задания подписи. Храните их в закрытом каталоге и удалите после прогона. [Процедура одноразовой подписи](https://github.com/1521572-lang/xgw/blob/c32bc618eb5d66b1034c167fb5bc37a9dc015337/docs/handoff/P1-ANDROID-UPDATE-PREFLIGHT-2026-11-30.md)

В новом release APK проверьте `net.xgw.android`, arm64-v8a, штатные геоданные и ожидаемый отпечаток временного сертификата. Проверка `python3 -B android/verify_apk_update.py --apksigner "$SIGN" --apkanalyzer "$ANALYZE" "$OLD_APK" "$NEW_APK"` должна принять пару. Повторите сравнение с кандидатом, подписанным другим одноразовым сертификатом, и запишите ожидаемый отказ `CERTIFICATE`. Укажите дату и версии SDK и JDK. Если отсутствует инструмент или архив, отметьте соответствующую фазу `BLOCKED` и завершите остальные доступные фазы.

## D. Отчёт

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_a2-xray-android-26-11-9.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, SHA кандидата, SHA-256 бандла, ОС, исходы `PIN`, `ARCHIVE_DIGESTS`, `DEBUG_ABI`, `TAMPER_REJECTED`, `RELEASE_ARM64`, `APK_UPDATE` и `CERTIFICATE_MISMATCH`. Приложите причины блокировок и первое обезличенное расхождение. APK, ключи и полные логи остаются локально.

Проход выполняется вручную. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру сборки Android с двумя наборами закреплённых архивов и одноразовой подписью.
