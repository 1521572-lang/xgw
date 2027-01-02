# ThinkCentre · P0 · Автономная проверка Android 0.2.0 и конфигурации телефона (итог: BLOCKED)

**Итог: BLOCKED.** В автономной VM подтверждены все независимые проверки, но
**Gradle/APK-фазы заблокированы отсутствием обязательных входов и кэша**. PASS:
**PIN**; **SOURCES** 68/68 (с нормализацией `gradlew.bat` CRLF→LF, см. первый сбой);
**INVENTORY 20/20**; **CONTRACTS 78/78** (18 APK + 60 appapi); **PANEL** (`node --check`
rc=0); **WEB_READS 52/52**; **XRAY 1/1** с Linux Xray 26.11.9, geoip.dat и geosite.dat;
**KOTLIN** — компиляция 6 классов (`kotlinc` 2.3.20, JDK 21.0.13.1, JUnit 4.13.2,
Hamcrest); **JVM_LOCAL — OK (11 tests)** (ConfigCheck 4, VpnSession 4, PanelPolicy 3).
BLOCKED: **LINT** (`ruff` отсутствует); **GRADLE / VERSION_8 / UNSIGNED / JVM**
(нет `gradle-9.6.1-bin.zip`, кэша модулей Gradle и `android.jar` в VM);
**APK / SIGNATURE / MANIFEST / UPDATE / HISTORICAL / EQUAL / PIN_MISMATCH**
(нет Gradle, `Xray-android-arm64-v8a.zip`, `Xray-android-amd64.zip`, кэша и
SDK/NDK-инструментов в VM). На хосте SDK/NDK, распакованный Gradle 9.6.1, JDK, Kotlin,
JUnit и Hamcrest есть, но три обязательных ZIP и кэш модулей отсутствуют — поэтому
сборка APK невозможна. A31-P0.6 и Android-часть A31-P1.3 — **BLOCKED** (JVM-часть
подтверждена, сборка приложения — нет). `CI=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p0-a31-android-offline-2027-01-02-edc4bd82` |
| task_sha / task_sha256 | `d13e647d…` / `2581a2d212c7977aedab1b0e318340d96d8cda861b77a1c1af8345a6dbf25fe6` |
| candidate / parent / android | `edc4bd82…` / `4a1c111b…` / `7e48111c…` |
| merge / orig / sub / base / target / old | `07a47c3b…` / `6cd6d8fa…` / `58b32813…` / `8bc9b21a…` / `30bff0ad…` / `cf36f302…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-android-offline-20270102` / `5d9f83ce…` |
| docs_head | `32b5c4197cf7a9c327266699bba49cf5497ccd30` |
| previous_report / task | `912b4881…` (MD `4001d8cb…`, JSON `a85cf857…`) / `51536220…` (SHA `5c8fe158…`, бандл `2a043043…`) |
| Android report / task | `9e4e843b…` (MD `7d1bf249…`, JSON `55c2deb6…`) / `289b1e64…` (бандл `34151bcc…`) |
| wave1 report / task | `9bb67328…` (MD `0da53ef5…`, JSON `bb82e999…`) / `14ff8fca…` (бандл `b0989ad2…`) |
| Время | VM `11:09:29–11:15:19Z` (350 с); гость `11:11:16–11:15:09Z` (233 с); `finished_at_utc=2027-01-02T11:18:09Z` |

## Коммиты (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `edc4bd82cf21da25e6e7bc75483f3bbfa0567aed` |
| parent | `4a1c111b4fbc7a6a2ada9098f7f3186fa668d6f4` |
| android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| sub | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| old | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| previous_report | `912b488112702bb7a2b578f8ad833a40075e6704` |
| previous_task | `5153622093ce72974aa9e0332a38013a534f3c93` |
| android_report | `9e4e843b67730c198aa42876749c30f09b58d713` |
| android_task | `289b1e64080f4a9270e0cc942499e58f170c96c0` |
| wave_report | `9bb673288219f0464cc28e215b34b922f234cd67` |
| wave_task | `14ff8fca33db80fd8207d40e8b683135441a060d` |

## A: привязка, источники, входы

- **PIN=PASS:** задача `d13e647d…` с родителем `912b4881…`, `task^^`=`32b5c419…`,
  `task^^^`=`51536220…`; бандл `5d9f83ce…`; android `7e48111c…`; родители/merge/orig/
  база/цель/old; три прежних отчёта/ТЗ/бандла сверены; изменены 2 пути:
  `docs/helpers/android_offline_inputs.py`, `tests/test_android_offline_inputs.py`;
  дерево `android` совпадает с `7e48111c…`.
- **SOURCES=PASS (68 строк, SHA `dc68e1f5…`):** 56 файлов кандидата + 12 свидетельств;
  на хосте 68/68 по `git show`. В госте 55/56 совпали напрямую; `gradlew.bat` — после
  нормализации CRLF→LF (см. первый сбой).
- **INPUTS (8 строк, SHA `dc3be754…`):** helper вернул `rc=1` (ожидаемо: не хватает
  трёх ZIP), `integrity=OK`; 5 из 8 входов присутствуют и совпали:
| Вход | Байт | Ожидаемый SHA-256 | Статус |
| --- | --- | --- | --- |
| `candidate.tar` | 52766720 | `571ba530e45b5e5da6096021ed8056800b743c16300fd2f4899589d3aa2ad5ae` | MATCH |
| `files` | 76 | `774bb469471e6595ff37162496bcbcfe50202a7540cc16c35ceb4607f920f19f` | MATCH |
| `Xray-android-arm64-v8a.zip` | — | `edcefc25b9b3195b11e18624c8269a969d6aabc39c6298a9a5ab29de15d46f3b` | MISSING |
| `Xray-android-amd64.zip` | — | `48c266cdb9660dade968814e2f91d84e6aff534b7c3762ca3e385fb8aa475bd8` | MISSING |
| `gradle-9.6.1-bin.zip` | — | `9c0f7faeeb306cb14e4279a3e084ca6b596894089a0638e68a07c945a32c9e14` | MISSING |
| `xray` | 35434620 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` | MATCH |
| `geoip.dat` | 2950563 | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` | MATCH |
| `geosite.dat` | 7760982 | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` | MATCH |
- **ANCESTRY (8 строк, SHA `b9c9e18b…`):** parent `0/1`, android `0/156`, merge `0/6`,
  orig `0/147`, base `0/158`, target `0/159`, sub `0/19`, old `0/99`.
- **ENVIRONMENT:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, Node
  18.19.1; сеть только `lo`, `-nic none`; вход и tools — `ro`, результат — `rw`.

## Доступные проверки (PASS)

- **INVENTORY 20/20** (`test_android_offline_inputs.py`): подмены шести входов,
  повреждённый JAR, ссылка, каталог; отсутствие SDK не скрывает XRAY и JVM_LOCAL.
- **CONTRACTS 78/78**: `test_verify_apk_update` 18 + `test_appapi` 60; 0 skip/fail.
  Карточка ожидала 18 + 59; фактически appapi 60 (+1), а XRAY — отдельно 1; всего
  appapi 61. Отказов нет.
- **PANEL:** `node --check android/app/src/main/assets/app.js` — rc=0.
- **WEB_READS 52/52**: `# tests 52`, `# pass 52`, `# fail 0`, `# skipped 0`.
  Карточка ожидала 46; фактически 52 (+6), все прошли.
- **XRAY 1/1** (12,31 с): `test_phone_config_passes_live_xray_test` с Linux Xray
  26.11.9 (`e87bce58…`), geoip.dat (`283119b5…`) и geosite.dat (`daaae976…`);
  два синтетических конфига без TUN и сетевого обмена.
- **KOTLIN** (rc=0): `kotlinc` 2.3.20, JDK 21.0.13.1, JUnit 4.13.2, Hamcrest — собраны
  `ConfigCheck`, `PanelPolicy`, `VpnSession` и их тесты.
- **JVM_LOCAL**: `OK (11 tests)` — ConfigCheckTest 4, VpnSessionTest 4,
  PanelPolicyTest 3; 0 failed/skipped.

## Заблокированные фазы и причины

- **LINT — BLOCKED:** `ruff` отсутствует в VM и на хосте.
- **GRADLE — BLOCKED:** `ready GRADLE=false`; отсутствуют `gradle-9.6.1-bin.zip`,
  `android.jar` в VM и каталог `GRADLE_USER_HOME/caches/modules-2/files-2.1`.
  На хосте распакованный Gradle 9.6.1 есть, но ZIP и кэш модулей — нет.
- **VERSION_8 / UNSIGNED / JVM — BLOCKED:** зависят от `ready GRADLE`; не запускались.
- **APK / SIGNATURE / MANIFEST / UPDATE / HISTORICAL / EQUAL / PIN_MISMATCH — BLOCKED:**
  нет Gradle ZIP/кэша, `Xray-android-arm64-v8a.zip` и `Xray-android-amd64.zip`,
  SDK/NDK/CMake/aapt2/apksigner/apkanalyzer в VM. Ключи не создавались, APK не собирался.
- **A31-P0.6 — BLOCKED:** 11 JVM-тестов и панель подтверждены; сборка приложения и
  проверка процесса/службы на устройстве не выполнены.
- **A31-P1.3 Android — BLOCKED:** JVM/helper/контракты/XRAY прошли; Gradle ZIP и JAR,
  отказ версии 8, отказ неподписанной сборки, APK и четыре решения допуска не проверены.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | ТЗ d13e647d, бандл 5d9f83ce, родители/merge/orig/база/цель/android/old, три прежних отчёта/ТЗ/бандла (readiness 912b4881, Android 9e4e843b, wave1 9bb67328), 68 источников, 8 входов, окружение; changed_files 2; android-дерево совпадает с 7e48111c; ancestry 8 строк b9c9e18b… |
| **SOURCES** | **PASS** | 68 источников: 56 файлов кандидата + 12 свидетельств; на хосте сверены по git show (68/68); в госте 55 из 56 файлов совпали напрямую, gradlew.bat — после нормализации CRLF→LF, т.к. .gitattributes задаёт *.bat eol=crlf, а ведомость хранит git-blob (LF); SHA нормализованного файла равен 59328c7a…; см. первый сбой |
| **INVENTORY** | **PASS** | tests/test_android_offline_inputs.py: 20/20 passed, 0 skipped/failed; проверены отказы при подмене шести входов, повреждении JAR, ссылке и каталоге; отсутствие SDK не скрывает XRAY и JVM_LOCAL |
| **CONTRACTS** | **PASS** | 78/78 passed: test_verify_apk_update 18 + test_appapi 60; 0 skipped/failed. Карточка ожидала 18 + 59; фактически appapi 60 (+1), XRAY отдельно 1 — всего appapi 61; отказов нет |
| **PANEL** | **PASS** | node --check android/app/src/main/assets/app.js: rc=0, синтаксис корректен |
| **WEB_READS** | **PASS** | node tests/test_panel_reads_web.cjs: # tests 52, # pass 52, # fail 0, # skipped 0. Карточка ожидала 46; фактически 52 (+6) — все прошли |
| **XRAY** | **PASS** | tests/test_appapi.py::test_phone_config_passes_live_xray_test: 1/1 passed за 12,31 с с Linux Xray 26.11.9 (e87bce58…) и geoip/geosite (283119b5…/daaae976…); два синтетических конфига без TUN и сетевого обмена |
| **KOTLIN** | **PASS** | Компиляция трёх основных и трёх тестовых Kotlin-классов kotlinc 2.3.20 (JDK 21.0.13.1, JUnit 4.13.2, Hamcrest) — rc=0; unit.jar собран; ошибок нет |
| **JVM_LOCAL** | **PASS** | JUnitCore: OK (11 tests) — ConfigCheckTest 4, VpnSessionTest 4, PanelPolicyTest 3; 0 failed/skipped; JVM-тесты выполнены без SDK |
| **LINT** | **BLOCKED** | ruff отсутствует в VM и на хосте (command -v ruff — нет); фаза не запускалась; исходники Android и helper не линтованы локально; CI=NOT_RUN |
| **GRADLE** | **BLOCKED** | ready GRADLE=false: отсутствуют вход gradle-9.6.1-bin.zip, android.jar в VM и каталог кэша GRADLE_USER_HOME/caches/modules-2/files-2.1; на хосте есть распакованный Gradle 9.6.1 и SDK, но ZIP и кэш модулей отсутствуют; --offline сборка не запускалась |
| **VERSION_8** | **BLOCKED** | Не запускалась: зависит от ready GRADLE (нет Gradle ZIP/кэша/android.jar в VM) |
| **UNSIGNED** | **BLOCKED** | Не запускалась: зависит от ready GRADLE; отрицательный отказ неподписанной сборки не проверен |
| **JVM** | **BLOCKED** | Gradle-задача :app:testDebugUnitTest не запускалась (ready GRADLE=false); JVM_LOCAL отдельно прошёл 11/11 |
| **APK** | **BLOCKED** | Не собирался: нет Gradle ZIP/кэша, Xray-android-arm64-v8a.zip и Xray-android-amd64.zip, SDK/NDK/cmake/aapt2/apksigner/apkanalyzer в VM; сборка технически невозможна в этом проходе |
| **SIGNATURE** | **BLOCKED** | Временный ключ и подпись не создавались; фаза подписи пропущена, т.к. APK не готов |
| **MANIFEST** | **BLOCKED** | apkanalyzer не запускался (нет APK и SDK в VM) |
| **UPDATE** | **BLOCKED** | Проверка обновления 8→9 не выполнялась (нет APK и APK-входов) |
| **HISTORICAL** | **BLOCKED** | Проверка исторического APK не выполнялась (нет собранного APK) |
| **EQUAL** | **BLOCKED** | Проверка равного APK не выполнялась |
| **PIN_MISMATCH** | **BLOCKED** | Проверка несовпадения сертификата не выполнялась |
| **A31_P0_6** | **BLOCKED** | JVM_LOCAL 11/11 и панель подтверждены; сборка приложения (Gradle/APK) и проверка процесса/службы на устройстве не выполнены — нет Gradle ZIP/кэша/SDK в VM |
| **A31_P1_3_ANDROID** | **BLOCKED** | JVM-тесты, helper, контракты и XRAY прошли; Android-часть (Gradle ZIP и JAR, отказ версии 8, отказ неподписанной сборки, APK и четыре решения допуска) заблокирована отсутствием трёх ZIP и кэша |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (ELAPSED_S=350), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; SHA256SUMS (5 строк, SHA 8a13f956…) и SHA256SUMS.sha256 (SHA 11bb1d86…) проверены в VM и на хосте |

## Первые сбои и локальные поправки

1. **SOURCES (VM):** `candidate/android/gradlew.bat: FAILED` — в архиве 2848 Б (CRLF,
   SHA `d539676c…`), в ведомости 2766 Б (git-blob LF, SHA `59328c7a…`). Причина —
   `.gitattributes`: `*.bat text eol=crlf`; `git archive` материализует CRLF. Нормализация
   CRLF→LF даёт ровно `59328c7a…`; остальные 55 файлов совпали напрямую. Локальная
   проверка исправлена на нормализацию; исходники не менялись. Это несоответствие
   ведомости и способа распаковки, не порча продукта.
2. **KOTLIN:** `InternalError: Error loading java.security file` — перенесённый JDK
   содержал в `conf/security` символические ссылки на системный каталог `java-21-openjdk/security`,
   отсутствующие в VM. После копирования `java.security`, `java.policy`, `nss.cfg` и
   файлов `policy/` в tools фаза прошла (`rc=0`).
3. **JVM_LOCAL/результаты:** Hamcrest взят как чистый subset `org.hamcrest` (108 классов)
   из `testFramework.jar`; из образа результата удалён `lost+found`, иначе
   `sha256sum -- *` в E падал на каталоге; после этого `SHA256SUMS.sha256` создан и
   проверен.

## Результаты и SHUTDOWN

- **6 файлов результата:** `inputs.json`, `phases`, `summary.json`, `xml.sha256`,
  `SHA256SUMS`, `SHA256SUMS.sha256`; сырые XML/логи оставлены в VM.
  `SHA256SUMS` — 5 строк, SHA `8a13f9563f9cd0fcd9cce2de6ff0d84fc87a1110ea1c328e2563dccda5daba60`;
  `SHA256SUMS.sha256` — 77 Б, SHA
  `11bb1d86175b472a9abf5650c69ae2d864043bc8b0c0c37c4de12a52ce767a65`, строка
  `8a13f9563f9cd0fcd9cce2de6ff0d84fc87a1110ea1c328e2563dccda5daba60  SHA256SUMS`.
- **SHA-256 XML:** `CONTRACTS.xml` `c9e77f2f…`, `INVENTORY.xml` `bb964939…`,
  `XRAY.xml` `8eb0aec2…` (содержимое не публикуется).
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=350`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `AND_INNER_RC=0`, `AND_END_UTC=11:15:09Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными,
временными HOME/TMPDIR/XDG_RUNTIME_DIR/XGW_ROOT и отдельными носителями входов,
инструментов и результатов. Реальные устройства, телефон, шлюз, VPN, рабочие данные и
сеть не затрагивались; на хосте не запускались код проекта, инструменты Android и
сборки. Ключ владельца не использовался, APK не создавался и не публиковался.
`CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (68), `INPUTS=PASS` (5/8; 3 ZIP отсутствуют), `INVENTORY=PASS`
20/20, `CONTRACTS=PASS` 78/78, `PANEL=PASS`, `WEB_READS=PASS` 52/52, `XRAY=PASS` 1/1,
`KOTLIN=PASS`, `JVM_LOCAL=PASS` 11/11, `LINT=BLOCKED`, `GRADLE=BLOCKED`,
`VERSION_8=BLOCKED`, `UNSIGNED=BLOCKED`, `JVM=BLOCKED`, `APK=BLOCKED`,
`SIGNATURE=BLOCKED`, `MANIFEST=BLOCKED`, `UPDATE=BLOCKED`, `HISTORICAL=BLOCKED`,
`EQUAL=BLOCKED`, `PIN_MISMATCH=BLOCKED`, `SHUTDOWN=PASS`, **`OVERALL=BLOCKED`**;
`CI=NOT_RUN`. Для разблокировки Gradle/APK нужны три проверенных ZIP
(`gradle-9.6.1-bin.zip`, `Xray-android-arm64-v8a.zip`, `Xray-android-amd64.zip`),
рабочий кэш Gradle и перенос SDK/NDK/CMake в VM.

## Выходы и SHA256SUMS

| # | Файл | SHA-256 |
| --- | --- | --- |
| 1 | `inputs.json` | `0004a2fbce493d950b582a13d967826ce3f698887b2e52a420a0a8cc932108ee` |
| 2 | `phases` | `780d8fd8c01f7839c5ef38106805464f6e1d5ad524d5d429c1ae050d4c342739` |
| 3 | `summary.json` | `5f5dc380dbb4196de9c595e96cb393d35110b9de923558ad6cfb99f96bd64d0f` |
| 4 | `xml.sha256` | `9ba1d9b8c08400bed738d29a7bd22431f34aa6f5a05a05298705df9a08509309` |
| 5 | `SHA256SUMS` | `8a13f9563f9cd0fcd9cce2de6ff0d84fc87a1110ea1c328e2563dccda5daba60` |
| 6 | `SHA256SUMS.sha256` | `11bb1d86175b472a9abf5650c69ae2d864043bc8b0c0c37c4de12a52ce767a65` |

Содержимое `SHA256SUMS`:

```
0004a2fbce493d950b582a13d967826ce3f698887b2e52a420a0a8cc932108ee  inputs.json
780d8fd8c01f7839c5ef38106805464f6e1d5ad524d5d429c1ae050d4c342739  phases
5f5dc380dbb4196de9c595e96cb393d35110b9de923558ad6cfb99f96bd64d0f  summary.json
9ba1d9b8c08400bed738d29a7bd22431f34aa6f5a05a05298705df9a08509309  xml.sha256
```

## changed_files (2 пути от родителя)

```
docs/helpers/android_offline_inputs.py
tests/test_android_offline_inputs.py
```
