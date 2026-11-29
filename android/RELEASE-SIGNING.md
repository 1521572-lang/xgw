# Подпись APK XGW

Сборка release использует набор переменных окружения. Держите keystore за пределами
репозитория и получайте пароли из защищённого хранилища. Значения паролей не передаются
параметрами командной строки. Используйте `--no-configuration-cache` для release, чтобы
конфигурация сборки с ключом и паролями не попадала в кэш. [Подпись Android](https://developer.android.com/studio/publish/app-signing) · [Кэш конфигурации Gradle](https://docs.gradle.org/current/userguide/configuration_cache_requirements.html#config_cache:secrets)

| Переменная | Значение |
|---|---|
| `XGW_ANDROID_KEYSTORE` | Абсолютный путь к файлу keystore за пределами рабочего дерева. |
| `XGW_ANDROID_STORE_PASSWORD` | Пароль хранилища. |
| `XGW_ANDROID_KEY_ALIAS` | Имя записи закрытого ключа. |
| `XGW_ANDROID_KEY_PASSWORD` | Пароль закрытого ключа. |
| `XGW_ANDROID_CERT_SHA256` | SHA-256 DER-сертификата владельца ключа, 64 hex-символа. Для публичного обновления сверить отпечаток с одобренным сертификатом, полученным независимо от файла keystore. |

Запускать из каталога `android`. Путь `xgw.xrayDir` указывает на каталог проверенных
Android-архивов Xray из [конфигурации сборки](app/build.gradle.kts).

~~~bash
./gradlew --no-configuration-cache -Pxgw.xrayDir=/path/to/xray/26.10.21 :app:verifyXgwReleaseSigning :app:assembleRelease
apksigner verify --print-certs app/build/outputs/apk/release/app-release.apk
~~~

Релизную сборку можно проверять временным сертификатом в отдельной рабочей копии.
Для публикации допуск даёт подтверждённый ключ владельца и проверка подписи готового APK.
Debug остаётся сборкой `net.xgw.android.dev` и использует обычную подпись Android SDK.

## Проверка APK перед обновлением

Для сборки кандидата задайте утверждённый номер через `-Pxgw.versionCode=N`. Он должен быть больше номера APK, который предстоит обновить. Если свойство не задано, Gradle использует 8.

Из каталога `android` укажите точный предыдущий APK и кандидат. Нужны `apksigner` из Build Tools и `apkanalyzer` из cmdline-tools. Если их нет в PATH, передайте пути через одноимённые параметры.

~~~bash
python3 -I -B verify_apk_update.py /path/to/previous.apk /path/to/candidate.apk
~~~

Код 0 означает, что оба файла прошли проверку подписи, оба пакета имеют идентификатор `net.xgw.android`, SHA-256 единственного сертификата совпадает и полный versionCode кандидата больше. Код 1 означает несовместимость пакета, номера или сертификата. Код 2 означает, что файл или проверку не удалось подтвердить. Для обновления с ротацией ключа и для split APK нужна отдельная процедура. Сохранность привязки и локальных данных проверяется на телефоне в согласованном окне. [apksigner](https://developer.android.com/tools/apksigner) · [apkanalyzer](https://developer.android.com/tools/apkanalyzer)

На ThinkCentre проверены семь пар APK и полная Gradle release-сборка с versionCode 9. Рабочий сертификат и сохранность данных при обновлении телефона проверяются отдельно. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/faf68f3c0a47bb39eb7a71676ddab6a56e8948e0/docs/reports/2026-11-29T214008Z_p1-android-update-preflight.md)

## Обновление ранее установленной сборки

У [исторического APK с versionCode 8](apk/XGW-android-8.apk) идентификатор
`net.xgw.android` и сертификат `CN=Android Debug` с SHA-256
`85ad9431d3b1aba3893c8b00a714332c0ecb2a300b5ef43ed8e8dcf62603fa75`.
Установленный APK может отличаться, поэтому проверять сертификат именно той сборки,
которую предстоит обновить.

- Для обновления на месте использовать владеющий прежней подписью keystore через
  явную конфигурацию. До выпуска сверить отпечатки старого и нового APK, поднять
  versionCode и проверить обновление с сохранением состояния на тестовом телефоне.
- Для перехода на новый ключ сначала сверить возможность ротации на поддерживаемых
  версиях Android. Нужен прежний ключ, проверенная цепочка ротации и испытание обновления
  на тестовом устройстве. Ротация APK этим изменением не включена.
- Если подтверждённого пути обновления на месте нет, согласовать отдельное окно для
  переустановки. Зафиксировать адрес шлюза, параметры и способ повторной привязки.
  Удаление пакета удаляет локальные данные приложения и его ключи Android Keystore.
  После новой установки проверить повторную привязку и запуск VPN. Удаление на рабочем
  телефоне выполняется только после согласования с владельцем.

[Правила обновления Android](https://developer.android.com/studio/publish/app-signing#considerations) · [Проверка и ротация подписи](https://developer.android.com/tools/apksigner)
