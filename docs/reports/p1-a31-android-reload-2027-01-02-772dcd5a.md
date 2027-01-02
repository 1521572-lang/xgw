# ThinkCentre · P1 · Android · Обновление списка серверов во время запуска VPN (итог: PASS)

**Итог: PASS** для блока A31-P0.6 (JVM-переходы и порядок вызовов). Подтверждены
**46/46** файлов, **LINKAGE=PASS** (просмотр исходников), воспроизведение дефекта на
родителе (**BASELINE: `SIGNALS=0 RELOAD=false`**) и его исправление
(**CANDIDATE: `SIGNALS=1 RELOAD=true`**), а также **24/24** теста JVM без пропусков:
`ConfigCheckTest` 10, `VpnSessionTest` 11 (5 прежних + **6 новых**), `PanelPolicyTest` 3
— итого 18 прежних + 6 новых. VM — 112 с, **SHUTDOWN=PASS**, образ `56c6af44…` не
изменён. `GRADLE=BLOCKED`, `APK=BLOCKED`, `LINT=BLOCKED` по предыдущему отчёту;
`APK_BUILD=NOT_RUN`, `REAL_SIGNING=NOT_RUN`, `PHONE=NOT_RUN`, `LIVE_VPN=NOT_RUN`,
`CI=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-android-reload-2027-01-02-772dcd5a` |
| task_sha / task_sha256 | `4e2b5103…` / `e86706a90b6625d2bb49382e9098f88ca546baa675fdf3184b8d4f8d6571c504` |
| candidate / parent / android | `772dcd5a…` / `d0773996…` / `7e48111c…` |
| merge / orig / base / target / sub / old | `07a47c3b…` / `6cd6d8fa…` / `8bc9b21a…` / `30bff0ad…` / `58b32813…` / `cf36f302…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-android-reload-20270102` / `5dcfd5b5…` |
| docs_head | `a86f93ecea36d9cdd88f8530f1ba634f384365a6` |
| previous_report / task | `590a4839…` (MD `388deec4…`, JSON `72475e03…`) / `90fd070e…` (SHA `ff361cae…`, бандл `f85a14f9…`) |
| Android report / task | `52ff1b9b…` (MD `45b05835…`, JSON `6d1ce2b6…`) / `584b0b72…` (SHA `cbfd845a…`, бандл `f68fe2ac…`) |
| Время | VM `16:04:17–16:06:09Z` (112 с); гость `16:04:48–16:06:03Z` (75 с); `finished_at_utc=2027-01-02T16:09:16Z` |

## Коммиты (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `772dcd5a70cedabc48affd464cf2992e0dbec0e1` |
| parent | `d07739968b72668c21426b65332ef863d25ed1c2` |
| android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| sub | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| old | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| previous_report | `590a48395bae7b56d7e6230b606977ff931cef3c` |
| previous_task | `90fd070ec3b50524fa8cf92bd851f667282c7341` |
| android_report | `52ff1b9b537f4da8a38d4dd3489a8ab889094007` |
| android_task | `584b0b7219d00ad32404a50ff070890231e6d4e7` |

## A: привязка, входы, ведомости

- **PIN=PASS:** задача `4e2b5103…` с родителем `590a4839…`, `task^^`=`a86f93ec…`,
  `task^^^`=`90fd070e…`; бандл `5dcfd5b5…`; android `7e48111c…`; родители/merge/orig/
  база/цель/sub/old; два прежних отчёта/ТЗ/бандла (`590a4839/90fd070e` и
  `52ff1b9b/584b0b72`) сверены; изменены 4 пути: `MainActivity.kt`, `VpnSession.kt`,
  `XgwVpn.kt`, `VpnSessionTest.kt`; README/config/src/packaging/vpn_ui/third_party не
  менялись; android/app совпадает с `d0762d1c` по списку изменений.
- **SOURCES=PASS (54 строки, SHA `85b6c2e4…`)** — 46 файлов кандидата + 8 свидетельств;
  `gradlew.bat` исключён из сверки, как указано в карточке.
- **INPUTS=PASS (3 строки, SHA `52361d14…`):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `candidate.tar` | 52787200 | `1b98e9893dfbef87571703c023fe4789e063d01612c76520968e99f6d7bfeacf` |
| `files` | 226 | `ad839b681f056298be9a4de610eceb9e5b7c7ab138eb91ec5c67b53ebf00b3a5` |
| `previous.kt` | 2977 | `aeff2914e67e4236b68ca6820618f332c20e8cefd4f76402f6d35a2f425b79dc` |
- **GUEST=PASS (46 строк, SHA `6702df64…`):** guest-check.log — 46/46 OK.
- **ANCESTRY (8 строк, SHA `ace25833…`):** parent `0/1`, android `0/161`, merge `0/11`,
  orig `0/152`, base `0/163`, target `0/164`, sub `0/24`, old `0/104`.
- **ENVIRONMENT:** Ubuntu 24.04.5, Python 3.12.3; сеть только `lo`, `-nic none`;
  вход и tools — `ro`, результат — отдельный `rw`; рабочий каталог и VM-диски —
  на data-диске (новый layout).

## B: инструменты и LINKAGE

Инструменты: OpenJDK **21.0.13.1**, Kotlin **2.3.20**, JUnit **4.13.2**, Hamcrest —
чистый subset `org.hamcrest` (108 классов); `conf/security` JDK без битых/внешних
ссылок; комплект из постоянного кэша на data-диске.

**LINKAGE=PASS — проверка исходников, не выполнение:**

1. **MainActivity.fetchConfig:** подписанный `GET /api/phone-config`; `xray.save`
   сохраняет проверенный файл; при непустом `problem` возвращается ошибка **до**
   `RELOAD`; `RELOAD` отправляется только в состояниях `starting`/`on`, в `off`/`error`
   отсутствует. Оба пути обновления в `app.js` (ручная кнопка `vpn-fetch` →
   `vpnFetch()` → `fetchServers()` и автоматический `vpnTick` → `fetchServers()` при
   `on`/устаревшем списке) идут через `bridge("vpnFetch")` → `fetchConfig`.
2. **XgwVpn:** при пустом `active` команда `RELOAD` завершает запрос через
   `stopSelfResult(startId)` и возвращает `START_NOT_STICKY`; установление TUN остаётся
   в рабочем потоке (`tun.use { loop(session, it.fd) }`).
3. **loop:** `beginLaunch()` стоит до чтения числа серверов и `Native.start`; для
   устаревшего PID `publish("on")` пропущен, `waitFor` и `exited` — в `finally`;
   `STOP` имеет приоритет (`stopping → force`, затем `break`); упорядоченная
   перезагрузка (`wasReloaded`) обрабатывается до увеличения счётчика аварий.
4. **VpnSession:** нет ожидания процесса на главном потоке; `shutdown` ставит
   сигнал/ожидание/force в очередь `lifecycle`; PID принадлежит сеансу; `reloading`
   очищается в `wasReloaded`; одна активная сессия сохраняется (`launching`, `pid`,
   `runner`, `previous?.isAlive` в `XgwVpn`).

## C: BASELINE, CANDIDATE и JVM-тесты

- **BASELINE:** `previous.kt` + `LatePid.kt` скомпилированы (`BASE_COMPILE=0`);
  `RELOAD` до выдачи PID, затем PID 17: **`SIGNALS=0 RELOAD=false`** — запрос потерян,
  дефект родителя воспроизведён.
- **CANDIDATE:** `VpnSession.kt` + `Updated.kt` с `beginLaunch()` скомпилированы
  (`NEW_COMPILE=0`); тот же порядок: **`SIGNALS=1 RELOAD=true`** — запрос сохранён,
  устаревший процесс завершён один раз.
- **JVM_LOCAL:** `JAVA=0`, `KOTLIN_VERSION=0`, `KOTLIN=0`, `JVM_LOCAL=0`;
  `OK (24 tests)`; 0 failed/skipped.
- **Классы:** `ConfigCheckTest` 10 (4 прежних + 6 сохранения конфига),
  `VpnSessionTest` 11 (5 прежних + 6 новых), `PanelPolicyTest` 3 = **24**;
  **18 прежних** + **6 новых**.

| Новый случай | Критерий | Что подтверждено |
| --- | --- | --- |
| Новый случай | Критерий | Наблюдение |
| --- | --- | --- |
| `reloadDuringNativeStartRetiresLateChildOnce` | Окно запуска | до PID сигналов нет; два RELOAD дают один TERM для 71; первый запуск отклонён, второй для 72 принят; причина считана единожды |
| `reloadBeforeLaunchAndBetweenAttemptsNeedsNoSignal` | Между попытками | обновление до старта и во время паузы оставляет следующий запуск без дополнительного перезапуска |
| `stopWinsOverReloadDuringLaunch` | Остановка | после STOP ровно один force для 91; новый запуск отклонён |
| `lateReloadDoesNotSignalAnotherSession` | Смена сеанса | после закрытия старой сессии даже тот же PID в новой сессии не получает сигнал от старой |
| `repeatedUpdatesDuringRestartRetireEachObsoleteChildOnce` | Повтор | устаревшие 111 и 112 получают по одному сигналу, 113 принят |
| `backgroundSaveWhileWorkerIsStartingReachesNextLaunch` | Пересечение потоков | фоновое обновление на барьере: запуск 121 получает сигнал, опубликован только 122; настоящий рабочий поток и очередь, не таймеры |

- **18 прежних:** `ConfigCheckTest` 10 (`replacesOnlyTheValidatedFile`,
  `rejectedConfigKeepsPreviousFile`, `timeoutKeepsPreviousFile`,
  `interruptionKeepsPreviousFile`, `startFailureCleansTemporaryFile`,
  `failedRenameCleansTemporaryFile`, `noOutputAndNoEof`,
  `keepsDrainingAfterOutputLimit`, `successNeedsNoDiagnostic`,
  `interruptionReapsChildAndPreservesFlag`); `VpnSessionTest` 5
  (`stopDoesNotWaitOnCallerAndNextStartWaitsForCleanup`,
  `stopDuringLaunchAndDuringBackoff`,
  `refusesAnotherStartWhileTheOldWorkerStillOwnsResources`, `queuedStopCancelsLaunch`,
  `reloadStopsOnlyItsOwnRunningChildOnce`); `PanelPolicyTest` 3
  (`onlyLocalPageAndItsTwoResources`, `noNavigationOrAssetAliases`,
  `signedRequestsUseOnlyTheTwoPageOperations`).

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | Задача 4e2b5103, бандл 5dcfd5b5, родители/merge/orig/база/цель/android/old, два прежних отчёта/ТЗ/бандла (590a4839/90fd070e и 52ff1b9b/584b0b72) сверены; 54 источника, 3 входа, 4 пути, ancestry 8 строк ace25833… |
| **SOURCES** | **PASS** | 54/54 источника по Git (46 файлов кандидата + 8 свидетельств); guest.sha256 — 46 строк; guest-check.log — 46/46 OK; gradlew.bat исключён из сверки, как указано в карточке |
| **INPUTS** | **PASS** | 3 входа: candidate.tar 52 787 200 Б, files 226 Б, previous.kt 2977 Б; SHA совпали; в previous.kt — ровно один VpnSession.kt родителя |
| **GUEST** | **PASS** | 46/46 распакованных файлов; guest-check.log 46 строк; 12 grep-проверок LINKAGE в B прошли |
| **LINKAGE** | **PASS** | Проверка исходников (не выполнение): (1) MainActivity.fetchConfig сохраняет проверенный файл через xray.save, при problem непустом возвращает ошибку до RELOAD, RELOAD отправляется только в starting/on; оба пути обновления app.js (ручная кнопка vpnFetch и автоматический vpnTick/fetchServers) идут через vpnFetch→fetchConfig; (2) XgwVpn при пустом active завершает RELOAD через stopSelfResult(startId) и START_NOT_STICKY, TUN устанавливается в рабочем потоке tun.use; (3) beginLaunch() стоит до xray.info() и Native.start; при устаревшем PID publish(on) пропущен, waitFor/exited в finally, STOP имеет приоритет, ordered reload обрабатывается до увеличения счётчика аварий; (4) VpnSession не ждёт процесс на главном потоке, shutdown ставит сигнал/ожидание в очередь lifecycle, PID принадлежит сеансу, reloading очищается, сохраняется одна активная сессия |
| **BASELINE** | **PASS** | Компиляция previous.kt + LatePid.kt: BASE_COMPILE=0; загрузка RELOAD до PID, затем PID 17: SIGNALS=0 RELOAD=false — потеря запроса воспроизведена на родителе |
| **CANDIDATE** | **PASS** | Компиляция VpnSession.kt + Updated.kt с beginLaunch(): NEW_COMPILE=0; тот же порядок: SIGNALS=1 RELOAD=true — запрос сохранён и устаревший процесс завершён один раз |
| **NEW_CASES** | **PASS** | 6/6 новых случаев VpnSessionTest прошли: reloadDuringNativeStartRetiresLateChildOnce, reloadBeforeLaunchAndBetweenAttemptsNeedsNoSignal, stopWinsOverReloadDuringLaunch, lateReloadDoesNotSignalAnotherSession, repeatedUpdatesDuringRestartRetireEachObsoleteChildOnce, backgroundSaveWhileWorkerIsStartingReachesNextLaunch |
| **REGRESSION** | **PASS** | 18/18 прежних случаев: ConfigCheck 10 (4 прежних + 6 сохранения конфига), VpnSession 5 прежних, PanelPolicy 3; вместе с 6 новыми — 24/24 без пропусков |
| **JVM** | **PASS** | ConfigCheckTest 10, VpnSessionTest 11, PanelPolicyTest 3; KOTLIN=0, JVM_LOCAL=0, JUnitCore: OK (24 tests); 0 failed/skipped |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (ELAPSED_S=112), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; SHA256SUMS (3 строки, SHA e945ea31…) и SHA256SUMS.sha256 (SHA 179798e3…) проверены в VM и на хосте |

## D: результаты и SHUTDOWN

- 5 файлов результата: `logs.sha256`, `phases`, `summary`, `SHA256SUMS`,
  `SHA256SUMS.sha256`; JAR и сырые логи оставлены в VM.
- `SHA256SUMS` — 3 строки, SHA-256
  `e945ea313fef1779e9f3ed32d5c1930c9fc2d4f20600545189bc06e8b0bc4c25`;
  `SHA256SUMS.sha256` — 77 Б, SHA-256
  `179798e3a5d39ffacd460ad13ef825d3a1c7f2a57d2e5b3475f99c5b01016d2a`, строка
  `e945ea313fef1779e9f3ed32d5c1930c9fc2d4f20600545189bc06e8b0bc4c25  SHA256SUMS`.
- `logs.sha256` покрывает 9 логов: `BASELINE.log` `e3938625…`, `BASE_COMPILE.log`
  `e3b0c442…` (пустой), `CANDIDATE.log` `f32e6835…`, `JAVA.log` `1eb0e3f4…`,
  `JVM_LOCAL.log` `12260bd1…`, `KOTLIN.log` `e3b0c442…` (пустой), `KOTLIN_VERSION.log`
  `555fba7c…`, `NEW_COMPILE.log` `e3b0c442…` (пустой), `guest-check.log`
  `f1a9e5a0…`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=112`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `RLD_INNER_RC=0`, `RLD_END_UTC=16:06:03Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

Содержимое `SHA256SUMS`:

```
e8de0b5a06b4f794c93607785dc62164b302e5da0b97c461425386a851cb3ad6  logs.sha256
5032053809ba82b6167d895d56b759bffbc84710a2ce4a63145ab303b662dd8d  phases
af3e17f75c8d6a5d939798c380ca01a38552070b99ead1db69f44656c11f87ea  summary
```

Содержимое `logs.sha256`:

```
e393862593d31f348682ebb62ac73b8afec31d5054285cbf20b2d5c51b63f215  ./BASELINE.log
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  ./BASE_COMPILE.log
f32e6835557028bee233d958d1815517eb44332a88bc4e68d56d380d35428aea  ./CANDIDATE.log
1eb0e3f4c2cd02a7c19e5bcd6719dfa8a1f6b0aa17915805af1fa4d27b3bc8f7  ./JAVA.log
12260bd1249bfb63311000303dfad9b2df5fba48a8765f6a3b5971e929590166  ./JVM_LOCAL.log
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  ./KOTLIN.log
555fba7cc08238106c3efa18885fa2fb41360dbb577a6b585edaa6290c24128d  ./KOTLIN_VERSION.log
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  ./NEW_COMPILE.log
f1a9e5a060ff84d3665e1e3ff31227d5284acb289ebe5da5f1dd616bae9f5d29  ./guest-check.log
```

## Первые сбои и локальные поправки

- Продуктовых сбоев нет. До финального прогона было три локальных:
  1. локальная нарезка A сначала захватила не тот диапазон строк карточки — A
     перезапущен с корректным диапазоном, все проверки прошли;
  2–3. вспомогательный `summary` в госте использовал неопределённую `test_py`, затем
     искал `guest-check.log.log`; исправлено на `XGW_TEST_PY`/`python3` и
     `guest-check`. Карточные команды и код кандидата не менялись; финальный прогон
     прошёл с `GUEST_FILES 46` и `RLD_INNER_RC=0`.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), синтетические PID и
локальные процессы; реальный телефон, VPN, Xray, шлюз и сеть не запускались.
LINKAGE подтверждён просмотром исходников, а не исполнением Android-компонентов.
Сборка APK, реальная подпись, установка и проверка на телефоне остаются вне этого
прохода; `GRADLE=BLOCKED`, `APK=BLOCKED`, `LINT=BLOCKED` по предыдущему отчёту.
`CI=NOT_RUN`, `APK_BUILD=NOT_RUN`, `REAL_SIGNING=NOT_RUN`, `PHONE=NOT_RUN`,
`LIVE_VPN=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (54), `INPUTS=PASS` (3), `GUEST=PASS` 46/46,
`LINKAGE=PASS`, `JAVA=PASS`, `KOTLIN_VERSION=PASS`, `BASE_COMPILE=PASS`,
`BASELINE=PASS` (`SIGNALS=0 RELOAD=false`), `NEW_COMPILE=PASS`,
`CANDIDATE=PASS` (`SIGNALS=1 RELOAD=true`), `KOTLIN=PASS`, `JVM_LOCAL=PASS` 24/24
(18 прежних + 6 новых), `SHUTDOWN=PASS`, **`OVERALL=PASS`** для блока переходов
`RELOAD`/`STOP`; `CI=NOT_RUN`. Проверка переходов JVM принята; сборка APK, реальная
подпись и телефон остаются открытыми.

## changed_files (4 пути от родителя)

```
android/app/src/main/java/net/xgw/android/MainActivity.kt
android/app/src/main/java/net/xgw/android/VpnSession.kt
android/app/src/main/java/net/xgw/android/XgwVpn.kt
android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
```
