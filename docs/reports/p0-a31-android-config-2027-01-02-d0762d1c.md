# ThinkCentre · P0 · Android · Сохранение проверенного конфига и остановка VPN (итог: PASS)

**Итог: PASS** для блока JVM-проверки A31-P0.6. В автономной VM подтверждены
**47/47** распакованных файлов (`GUEST=PASS FILES=47`), **LINKAGE=PASS** (проверка
исходников `PhoneXray.save`, `VpnSession`, `XgwVpn`), компиляция Kotlin и **18/18**
JVM-тестов (`OK (18 tests)`): `ConfigCheckTest` 10, `VpnSessionTest` 5,
`PanelPolicyTest` 3 — **7 новых** сценариев (6 сохранения конфига + 1 отказ повторного
запуска) и **11 регрессионных**, без пропусков и отказов. Оба хеша `gradlew.bat`
подтверждены раздельно: Git LF **2766 Б** `59328c7a…` и архив CRLF **2848 Б**
`d539676c…`. VM — 264 с, **SHUTDOWN=PASS**, образ `56c6af44…` не изменён.
`GRADLE=BLOCKED`, `APK=BLOCKED`, `LINT=BLOCKED` по предыдущему отчёту `bb22d34b…`;
сборка приложения и проверка на телефоне остаются открытыми. `CI=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p0-a31-android-config-2027-01-02-d0762d1c` |
| task_sha / task_sha256 | `584b0b72…` / `cbfd845ab4aba1c99d9faeeb25f508a3f5b98efd61b9e343c7535b1761c3b9ca` |
| candidate / parent / android | `d0762d1c…` / `edc4bd82…` / `7e48111c…` |
| merge / orig / base / target / sub / old | `07a47c3b…` / `6cd6d8fa…` / `8bc9b21a…` / `30bff0ad…` / `58b32813…` / `cf36f302…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-android-config-20270102` / `f68fe2ac…` |
| docs_head | `6940677a970803ff632a83cefddb09c56be94566` |
| previous_report / task | `bb22d34b…` (MD `9e81a1cb…`, JSON `5b99b359…`) / `d13e647d…` (SHA `2581a2d2…`, бандл `5d9f83ce…`) |
| Android report / task | `9e4e843b…` (MD `7d1bf249…`, JSON `55c2deb6…`) / `289b1e64…` (бандл `34151bcc…`) |
| Время | VM `12:53:40–12:58:04Z` (264 с); гость `12:55:35–12:57:52Z` (137 с); `finished_at_utc=2027-01-02T13:00:43Z` |

## Коммиты (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `d0762d1cb6b209aec479836b2a49ddade05e1f2d` |
| parent | `edc4bd82cf21da25e6e7bc75483f3bbfa0567aed` |
| android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| sub | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| old | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| previous_report | `bb22d34bbd1373f50c051156ef571c07a3725c5d` |
| previous_task | `d13e647d1d2be64fbfcd3a6ee318730bbe0c9858` |
| android_report | `9e4e843b67730c198aa42876749c30f09b58d713` |
| android_task | `289b1e64080f4a9270e0cc942499e58f170c96c0` |

## A: привязка, входы, ведомости

- **PIN=PASS:** задача `584b0b72…` с родителем `bb22d34b…`, `task^^`=`6940677a…`,
  `task^^^`=`d13e647d…`; бандл `f68fe2ac…`; android `7e48111c…`; родители/merge/orig/
  база/цель/sub/old; два прежних отчёта и бандла сверены; изменены 4 пути:
  `ConfigCheck.kt`, `PhoneXray.kt`, `ConfigCheckTest.kt`, `VpnSessionTest.kt`
  (поставка вне android не менялась; android-дерево совпадает с `7e48111c…`).
- **SOURCES=PASS (55 строк, SHA `7eb9025d…`)**, **INPUTS=PASS (2 строки, SHA `b4aea6aa…`):**
<function inputrows at 0x7f337719d760>
- **GUEST=PASS (47 строк, SHA `beacfa58…`):** 47/47 распакованных файлов;
  `gradlew.bat` в архиве — CRLF 2848 Б `d539676c…`.
- **ANCESTRY (8 строк, SHA `679eebd0…`):** parent `0/1`, android `0/157`, merge `0/7`,
  orig `0/148`, base `0/159`, target `0/160`, sub `0/20`, old `0/100`.
- **ENVIRONMENT:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1; сеть только `lo`,
  `-nic none`; вход и tools — `ro`, результат — `rw`.

## Инструменты и JVM-прогон

- **JDK:** OpenJDK 21.0.13.1; `conf/security` заполнен реальными файлами, битых/внешних
  ссылок нет; **Kotlin:** 2.3.20; **JUnit:** 4.13.2; **Hamcrest:** чистый subset
  `org.hamcrest` (108 классов) из Android Studio testFramework.
- **Фазы:** `JAVA` 0, `KOTLIN_VERSION` 0, `KOTLIN` 0, `JVM_LOCAL` 0; результат
  `OK (18 tests)`; `KOTLIN.log` пуст (успешная компиляция без вывода).
- **Случаи:** `ConfigCheckTest` 10 (6 новых: `replacesOnlyTheValidatedFile`,
  `rejectedConfigKeepsPreviousFile`, `timeoutKeepsPreviousFile`,
  `interruptionKeepsPreviousFile`, `startFailureCleansTemporaryFile`,
  `failedRenameCleansTemporaryFile`; 4 регрессионных: `noOutputAndNoEof`,
  `keepsDrainingAfterOutputLimit`, `successNeedsNoDiagnostic`,
  `interruptionReapsChildAndPreservesFlag`);
  `VpnSessionTest` 5 (новый `refusesAnotherStartWhileTheOldWorkerStillOwnsResources`;
  регрессия `stopDoesNotWaitOnCallerAndNextStartWaitsForCleanup`,
  `stopDuringLaunchAndDuringBackoff`, `queuedStopCancelsLaunch`,
  `reloadStopsOnlyItsOwnRunningChildOnce`);
  `PanelPolicyTest` 3 (`onlyLocalPageAndItsTwoResources`, `noNavigationOrAssetAliases`,
  `signedRequestsUseOnlyTheTwoPageOperations`). Итого 18 = 7 новых + 11 регрессионных.

## LINKAGE (проверка исходников)

`PhoneXray.save` передаёт временный файл в проверку через
`val problem = saveCheckedConfig(config, text, ::test)`, проверяет процесс
`return checkConfigProcess(process)` и возвращает проблему до записи метаданных
`if (problem.isNotEmpty()) return problem`; метаданные пишутся только после успешной
замены. `VpnSession` проверяет `if (previous?.isAlive == true)`; `XgwVpn` закрывает TUN
через `tun.use { loop(session, it.fd) }`, вызывает `session?.shutdown()` из `onRevoke`
и защищает устаревшие уведомления `if (active === session)`. Это проверка исходников,
не исполнение Android-компонентов.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **REPLACEMENT** | **PASS** | ConfigCheckTest.replacesOnlyTheValidatedFile (1 из 6 новых): сохраняет прежний config.json во время валидации, проверяет новый текст, после успеха остаётся ровно один новый config.json; проверено JVM_LOCAL |
| **REJECTIONS** | **PASS** | rejectedConfigKeepsPreviousFile, timeoutKeepsPreviousFile, interruptionKeepsPreviousFile (3 из 6 новых): прежнее содержимое сохранено; после прерывания восстановлен флаг; проверено JVM_LOCAL |
| **FILE_ERRORS** | **PASS** | startFailureCleansTemporaryFile и failedRenameCleansTemporaryFile (2 из 6 новых): при исключении сохранён прежний конфиг, при ошибке переименования каталог остаётся на месте цели, временный файл удалён; проверено JVM_LOCAL |
| **RESTART_REFUSAL** | **PASS** | VpnSessionTest.refusesAnotherStartWhileTheOldWorkerStillOwnsResources (7-й новый случай): повторный запуск отклоняется до освобождения ресурсов старым потоком; проверено JVM_LOCAL |
| **REGRESSION** | **PASS** | 11 прежних случаев прошли: ConfigCheck 4 (noOutputAndNoEof, keepsDrainingAfterOutputLimit, successNeedsNoDiagnostic, interruptionReapsChildAndPreservesFlag), VpnSession 4 (stopDoesNotWaitOnCallerAndNextStartWaitsForCleanup, stopDuringLaunchAndDuringBackoff, queuedStopCancelsLaunch, reloadStopsOnlyItsOwnRunningChildOnce), PanelPolicy 3 (onlyLocalPageAndItsTwoResources, noNavigationOrAssetAliases, signedRequestsUseOnlyTheTwoPageOperations) |
| **LINKAGE** | **PASS** | Проверка исходников (не выполнение): PhoneXray.save → `val problem = saveCheckedConfig(config, text, ::test)`, `return checkConfigProcess(process)`, `if (problem.isNotEmpty()) return problem` — временный файл передаётся в проверку, метаданные пишутся только после успешной замены; VpnSession `if (previous?.isAlive == true)`; XgwVpn `tun.use { loop(session, it.fd) }`, `session?.shutdown()` в onRevoke, `if (active === session)` — защита устаревших уведомлений; LINKAGE=PASS |
| **GUEST** | **PASS** | GUEST=PASS FILES=47: все 47 распакованных файлов сверены по guest.sha256 (включая gradlew.bat CRLF d539676c…, 2848 Б), sources.sha256 — 55 строк по Git (gradlew.bat LF 59328c7a…, 2766 Б); оба хеша и размера подтверждены |
| **JVM** | **PASS** | JAVA 0, KOTLIN_VERSION 0 (kotlinc 2.3.20), KOTLIN 0, JVM_LOCAL 0; `OK (18 tests)`; 18/18 без пропусков и отказов; JVM-тесты выполнены без SDK |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (ELAPSED_S=264), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; SHA256SUMS (3 строки, SHA 8fa87612…) и SHA256SUMS.sha256 (SHA 7bb48747…) проверены в VM и на хосте |

## Выходы, ведомости и SHUTDOWN

- **5 файлов результата:** `summary`, `phases`, `logs.sha256`, `SHA256SUMS`,
  `SHA256SUMS.sha256`; логи и сырые данные остались в VM, в отчёт включены только
  обезличенные счётчики, имена тестов, хеши и результаты.
- `SHA256SUMS` — 3 строки, SHA-256
  `8fa87612b8dd7818862df588b1274c952cf8133be7ffe788ea4abdc777f0657d`;
  `SHA256SUMS.sha256` — 77 Б, SHA-256
  `7bb4874786d1794bc47e405c2a604df00b2e7447b20ba12b5a135fa8d220693c`, строка
  `8fa87612b8dd7818862df588b1274c952cf8133be7ffe788ea4abdc777f0657d  SHA256SUMS`.
- `logs.sha256`: `JAVA.log` `1eb0e3f4…`, `JVM_LOCAL.log` `2bdd8164…`, `KOTLIN.log`
  `e3b0c442…` (пустой), `KOTLIN_VERSION.log` `555fba7c…`, `guest-check.log` `d5843322…`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=264`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `CFG_INNER_RC=0`, `CFG_END_UTC=12:57:52Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

Содержимое `SHA256SUMS`:

```
e96c51d0361b2ed747f4b00d0741416321587628daefa8e20f613a99d5e5660e  logs.sha256
243db9c3b837650d1291cba55fdc6146444deafb08cf96b29c68bfc5d5000161  phases
19e3a7df5277a9818bf1d7ad8b06ad036f2f42515c4a6d71d2f446e7813ec262  summary
```

Содержимое `logs.sha256`:

```
1eb0e3f4c2cd02a7c19e5bcd6719dfa8a1f6b0aa17915805af1fa4d27b3bc8f7  ./JAVA.log
2bdd8164f2edda80f9139382a5fa23c8ffbe404b93f40612cea76da85fc832a9  ./JVM_LOCAL.log
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  ./KOTLIN.log
555fba7cc08238106c3efa18885fa2fb41360dbb577a6b585edaa6290c24128d  ./KOTLIN_VERSION.log
d5843322d1cb9ff7734da9adc87bb0d53d7bd488b1ffb178c1b89fc785f3d08e  ./guest-check.log
```

## Прежние фазы (справочно, отчёт `bb22d34b…`)

На родителе `edc4bd82…`: INVENTORY 20/20, CONTRACTS 18 APK + 60 appapi, XRAY 1/1
отдельно, PANEL, WEB_READS 52/52; **GRADLE=BLOCKED**, **APK=BLOCKED**, **LINT=BLOCKED**.
Сборка приложения по-прежнему требует Gradle 9.6.1 ZIP, двух Xray Android ZIP, кэша
Gradle и SDK/NDK/CMake в VM; проверка на телефоне — отдельный этап.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными и
локальными процессами; реальный телефон, шлюз, VPN и сеть не затрагивались. Ключи и APK
не создавались; сырые логи/пути не публиковались. `CI=NOT_RUN`,
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`,
`LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (55), `INPUTS=PASS` (2), `GUEST=PASS` 47/47,
`LINKAGE=PASS`, `JAVA=PASS`, `KOTLIN_VERSION=PASS`, `KOTLIN=PASS`, `JVM_LOCAL=PASS`
18/18 (7 новых + 11 регрессионных), `GRADLE=BLOCKED`, `APK=BLOCKED`, `LINT=BLOCKED`,
`SHUTDOWN=PASS`, **`OVERALL=PASS`** для блока сохранения конфига и остановки VPN;
`CI=NOT_RUN`. A31-P0.6: JVM-часть сохранения/остановки подтверждена; сборка приложения
и проверка на телефоне остаются открытыми.

## changed_files (4 пути от родителя)

```
android/app/src/main/java/net/xgw/android/ConfigCheck.kt
android/app/src/main/java/net/xgw/android/PhoneXray.kt
android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
```
