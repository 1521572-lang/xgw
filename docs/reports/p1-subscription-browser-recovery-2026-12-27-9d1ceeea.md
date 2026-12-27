# ThinkCentre · P1 · Подписки из архивов в Firefox и Chromium · восстановление окружения

**Итог: автоматическая приёмка — PASS (8/8 сессий, 8/8 браузерных размеров, 2/2 браузерных VM); `UI_MANUAL=BLOCKED`.**
Кандидат `9d1ceeea` меняет только helper'ы восстановления браузерного кеша и их
тест; поставка не изменена: `TREE=PASS` (710/710, 0 изменений), оба архива
совпали с закреплёнными. Принятый исторический кеш не найден
(`LOCATE=77 MISSING`), поэтому окружение собрано заново в отдельной
подготовительной VM и запечатано как **REBUILT**: Playwright `1.66.0`,
Firefox `162.0` (`firefox-1586`), Chromium `160.0.8195.19`
(`chromium-1259`, `chromium_headless_shell-1259`). Контракты — 29/29;
подготовка, SEAL, оверлеи, обе браузерные VM, аудит, очистка, манифесты и
выключение — PASS. Четыре Qt-сессии приняты из отчёта `0b408c79` как
`QT_PREVIOUS=PASS`; они не повторялись. Ручной осмотр не выполнялся
(`UI_MANUAL=BLOCKED`): графического сеанса в гостях нет, автоматические
результаты учтены отдельно.

`HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` —
`SKIPPED`; `LIVE_RUSTDESK`, `LIVE_YOUTUBE`, `DAY_SELECTIVE` — `NOT_RUN`.
Рабочий шлюз, службы, сеть, RustDesk, DNS, маршруты, конфигурация, БД и
журналы не затрагивались; `SYSTEMD_RELOAD_PENDING` остаётся открытым.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-browser-recovery-2026-12-27-9d1ceeea` |
| SHA ТЗ / SHA-256 карточки | `83c149f07ec62c607a0e8e08f70adc9ea2800ee2` / `159c05ff58041809ada6be53cd2bb3fde19ebe7d63568d13cb8ed6f7483d6773` |
| Кандидат / родитель | `9d1ceeeac464ddfdf30c44f74f78cca138a9866b` / `9ebdf2b003c98b227acdc76823670cdae81b13c3` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-browser-recovery-20261227`; `6c3c7b911e5d5802a63975f5fd5772fd27391b4600d36d2d1adb043ce934867b` |
| Tar-суммы | `candidate.tar` `03ed7b9ede67da12d583d5271c61d3425e854e09e3e0dcf613fb9071163139`; `parent.tar` `b2f9399f147a66358e50f4bdcf4bf246306e0931636c62d33000da9c0ddc84fc` |
| Архивы | контроль `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa`; кандидат `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` — сверены и использованы |
| Предыдущий отчёт / ТЗ | `0b408c79523af6bd3ba282f834e9f8a529844059` / `43f82ccf897630ea99bd2559c4e25bcaaa3b48dc`; MD `706b6da8…`, JSON `fb0a4c6b…` — сверены |
| Исторические ориентиры | ТЗ `2822ebaf…` (`dd965084…`), отчёт `b484ceb1…` (`5c302e5d…`); старые SHA-256 кеша `41128ebe…` / `f3e284ff…` — только ориентиры, новый кеш их не подменяет |
| TREE / identity | `TREE.json` `4b564976…`; `identity.json` `3b3ca2f9…`; `ok=true`, 710/710, `added=removed=changed=[]`; история `1/7/51`, `target_only=0`; `full52` (52 пути) `bf690298…`; helper-файлов 3 (`860ca220…`), поставка и `panel_demo/panel_server_tabs_browser/fake_tailscale` не менялись |
| Целевые ветки | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`) |
| Входы и архивы | `sources.sha256` `d6ad5ceb…`; контроль и кандидат — как выше; оба входа сверены |
| Принятая база | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — не изменена |
| Новый кеш (REBUILT) | `browser-base.qcow2` `7ae7f78f1ab5926b2e26a8e84c2c8c51ccc49ee8156f747ef5b45b4e11849489`; `browser-base.json` `009d95badd1603fa85a6fad24e89129861c3c762192d40118391a2b65719c5b2`; запись источника кеша `c33fa140…`; подготовленный образ `8d5076a937ebfb6b35f510c1791ce385e6e469c1461f607d58cbaf7c8870acf6`; колесо Playwright `1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143` |
| Версии | Playwright `1.66.0`, greenlet `3.5.6`, Firefox `162.0`, Chromium `160.0.8195.19`; guest Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python `3.12.3`; host QEMU `8.2.2`, KVM, 4 vCPU, 4096 МБ |
| Окно подготовительной VM | `2026-12-27T05:56:21Z`–`06:09:42Z` (801 с), `QEMU_RC=0`, выключение `PASS` |
| Окно Firefox VM | `2026-12-27T06:18:59Z`–`06:25:02Z` (363 с), `QEMU_RC=0`, выключение `PASS`; гость `06:20:38Z`–`06:24:55Z` |
| Окно Chromium VM | `2026-12-27T06:25:10Z`–`06:30:11Z` (301 с), `QEMU_RC=0`, выключение `PASS`; гость `06:26:49Z`–`06:30:02Z` |
| Время отчёта | `started_at_utc=2026-12-27T05:52:57Z`, `finished_at_utc=2026-12-27T06:35:25Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | 41 с; цепочка `task^=0b408c79`, `prior^=7fafb84c`, `prior_prior=7fafb84c`; SHA карточки/бандла, tar-суммы, 52 пути, 24 поставляемых, `parent..code` = 3 файла; старая проверка `previous.json` (Qt 4/4, manifest `86a190b3…`) пройдена; `PIN=PASS` |
| `TREE` | **PASS** | 4 с; `TREE=PASS FILES=710 CHANGED=0`; `ok=true`, 710/710, история `1/7/51` |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; движения нет |
| `CONTRACTS` | **PASS** | 29/29 passed, 0 skipped (3,94 с): 20 новых проверок восстановления, 5 образов, 4 выключения; `CONTRACTS RC=0`; `contracts.xml` `35e55f56…` |
| `LOCATE` | **MISSING (77)** | исторический кеш по прежнему шаблону не найден; `{"origin":"MISSING"}`; ошибки входа нет — переход к C |
| `PREPARE` | **PASS** | 801 с; `apt-get update`, `python3-venv` уже установлен; колесо Playwright скачано и сверено по SHA-256, установлены `greenlet 3.5.6` и `playwright 1.66.0`; `DEPENDENCIES_firefox=0`, `DEPENDENCIES_chromium=0`, `DOWNLOAD_firefox=0`, `DOWNLOAD_chromium=0`; сборки `firefox-1586`, `chromium-1259`, `chromium_headless_shell-1259` подтверждены; `BROWSER_SETUP=PASS`, `PREP_SCRIPT_RC=0` |
| `PREP_SHUTDOWN` | **PASS** | `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; время выхода `06:09:42Z`; `PREP-SHUTDOWN.json` — PASS |
| `SEAL` | **PASS** | принятая база и подготовленный образ не изменены; новый самостоятельный образ `7ae7f78f…` (8,4 ГБ) и запись `009d95ba…` созданы в частном каталоге с правами 0400; запись источника кеша `c33fa140…`; `CACHE_SOURCE=REBUILT` |
| `CACHE_SOURCE` | **REBUILT** | исторические `41128ebe…`/`f3e284ff…` отсутствуют и не приписываются новому кешу; `origin=REBUILT`, Playwright 1.66.0 |
| `OVERLAY` | **PASS** | `OVERLAY_firefox=0`, `OVERLAY_chromium=0`; разные `trial.qcow2`, оба с backing на новый образ `7ae7f78f…`; overlay JSON `be408fa8…` / `e7de9012…` |
| `OFFLINE_GUEST` | **PASS** | обе VM без сети (`-nic none`, только `lo`), без установки XGW; `OFFLINE_GUEST RC=0` в обеих; `OFFLINE.log` `4079db5b…` |
| `ARCHIVE_DELTA` | **PASS** | в обеих VM `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=24`; `delta.log` `03be2845…` |
| `control/firefox` | **PASS** | 109 с; `RC=0`; 1280 и 390 — `VIEWPORT=… RESULT=PASS`, по два `SERVED_ASSETS=PASS FILES=8`; маркеры ARCHIVE/MANIFEST/IMPORTS/SUBSCRIPTION_UI — 10/10; лог `4e52c5f5…` |
| `candidate/firefox` | **PASS** | 122 с; `RC=0`; 1280 и 390 — PASS; `BROWSER=firefox VERSION=162.0`; лог `0301cb4f…` |
| `control/chromium` | **PASS** | 77 с; `RC=0`; 1280 и 390 — PASS; `BROWSER=chromium VERSION=160.0.8195.19`; лог `e5673210…` |
| `candidate/chromium` | **PASS** | 84 с; `RC=0`; 1280 и 390 — PASS; лог `a252502e…` |
| `AUDIT` | **PASS** | `BROWSER_AUDIT=PASS ENGINE=firefox SESSIONS=2 VIEWPORTS=4` и `… ENGINE=chromium …`; `AUDIT RC=0` в обеих; проверены 3 строки `rc.log` до очистки, точный порядок 10 маркеров, версии, `SERVED_ASSETS`, ширины, ARCHIVE/MANIFEST, импорт из префикса; `audit.log` `7a7c1b6a…` / `f6653044…` |
| `QT_PREVIOUS` | **PASS** | 4/4 Qt-сессии (`control/candidate` × `builtin/proton`) из отчёта `0b408c79`; `QT_PREVIOUS=PASS`; manifest `86a190b36ef924718bd71488f149a3809d4f89675c3f8c77de55cf46c7e6a9d4`; повторно не запускались |
| `CLEANUP` | **PASS** | обе VM: `BROWSER_CLEANUP RC=0` (`CLEANUP_FIRST=0 CLEANUP_FINAL=0`, ожидание 0,02/0,17 с), `CLEANUP RC=0`; netns пусты, временный `xgw-sub-ui-*` отсутствует, входы OK, идентификатор загрузки не менялся; `CLEANUP RC=0` |
| `MANIFEST` | **PASS** | Firefox: 11 файлов, `results.sha256` `911f138c…`; Chromium: 11 файлов, `acc50d7e…`; `MANIFEST RC=0` в serial, хостовая проверка всех записей — OK; после манифеста записей в каталог не было |
| `SHUTDOWN` | **PASS** | Firefox: `QEMU_RC=0`, выход `06:25:02Z`; Chromium: `QEMU_RC=0`, выход `06:30:11Z`; `qemu-img check` 0/0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; внутренний `poweroff` выполнен, fallback обвязки вернул 1 во время уже идущего выключения |
| `UI_MANUAL` | **BLOCKED** | графического сеанса в гостях нет; визуальный осмотр Proton/Qt/Firefox/Chromium вручную не выполнялся; автоматические 8/8 сессий учтены отдельно; ссылки/скриншоты не публиковались |
| `ARCHIVE` / `NATIVE_BUILD` | **SKIPPED** | архивная VM, нативная сборка, полный CI, установка и откаты не повторялись; поставка не менялась |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | на хосте `sudo` и изменение приоритетов не выполнялись |
| `HOST_READY` / `HOST_RELOAD` / `APPLY` | **SKIPPED** | рабочий шлюз, systemd, БД, RustDesk и трафик не затрагивались; `SYSTEMD_RELOAD_PENDING` открыт |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые проверки не входили в ТЗ |

## Матрица сессий и ширин

| Движок | Роль | Сессия | 1280 | 390 | Маркеры |
| --- | --- | --- | --- | --- | --- |
| Firefox `162.0` | `control` (`5e1b0a58…`) | PASS, 109 с | PASS | PASS | 10/10 |
| Firefox `162.0` | `candidate` (`b555e481…`) | PASS, 122 с | PASS | PASS | 10/10 |
| Chromium `160.0.8195.19` | `control` (`5e1b0a58…`) | PASS, 77 с | PASS | PASS | 10/10 |
| Chromium `160.0.8195.19` | `candidate` (`b555e481…`) | PASS, 84 с | PASS | PASS | 10/10 |
| Qt (предыдущий `0b408c79`) | `control`/`candidate` × `builtin`/`proton` | 4/4 PASS | — | — | 4/4 |

Итого: **8/8 сессий** (4 Qt ранее + 4 браузерных), **8/8 браузерных
размеров** (2 роли × 2 движка × 2 ширины), **2/2 браузерных VM** с разными
идентификаторами загрузки. Автоматический PASS 8/8 допустим: поставка и
пара архивов совпали, контракты прошли, оба браузерных аудита — PASS,
манифесты, очистка и выключение сверены.

## Что проверено в браузерных сессиях

- **Контроль:** все семь имён, включая «Белые списки»; стенд чувствителен
  к метке.
- **Кандидат:** шесть строк в «Все», по умолчанию два свежих ответа
  `Active` и `Slow`; «Белые списки» исключены; `Offline`, `Expired`,
  `Disabled`, `Waiting` — только в полном списке.
- Клавиатура и фокус (`Tab`, `Space`, `Escape`), `aria-pressed`, подсказки,
  групповые действия, переключение FreePool, обновление счётчиков свежих
  ответов `2 → 0 → 2`, отсутствие запросов записи и ошибок страницы;
  внешние серверы не использовались. Проверки выполнялись в двух контекстах
  шириной 1280 и 390 на каждую роль и движок; `SERVED_ASSETS=PASS FILES=8`
  выдан дважды в каждой сессии.

## Первая ошибка и восстановление

Сбоев продукта, стенда или установки в этом запуске не было
(`first_error=null`). Исходное состояние — отсутствие исторического кеша:
`LOCATE=77 MISSING`. Оно устранено штатной подготовкой C и SEAL с новым
происхождением `REBUILT`; старые хеши кеша не использовались и не
подменялись. Все четыре браузерные сессии и обе VM прошли с первой попытки;
повторов не было. Предыдущая причина блокировки (нет кеша в `0b408c79`)
закрыта; Qt-часть принята по ссылке на прошлый прогон.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `pin.log` / `identity.json` / `TREE.json` / `target-heads.txt` | PASS | `33899c8d…` / `3b3ca2f9…` / `4b564976…` / `80eafaf3…` |
| `contracts.xml` / `contracts.log` / `locate.json` | 29/29 / rc0 / MISSING | `35e55f56…` / `f780e213…` / `0494a641…` |
| `prep-serial.txt` / `PREP-SHUTDOWN.json` | PASS | `2a2213fd…` / `b766c513…` |
| запись источника кеша / `prepared-browser.qcow2` | REBUILT / 2,6 ГБ | `c33fa140…` / `8d5076a9…` |
| `browser-base.qcow2` / `browser-base.json` | REBUILT / 8,4 ГБ | `7ae7f78f…` / `009d95ba…` |
| `OVERLAY-firefox.json` / `OVERLAY-chromium.json` | PASS | `be408fa8…` / `e7de9012…` |
| Firefox: `control-firefox.log` / `candidate-firefox.log` | PASS | `4e52c5f5…` / `0301cb4f…` |
| Chromium: `control-chromium.log` / `candidate-chromium.log` | PASS | `e5673210…` / `a252502e…` |
| `results.sha256` Firefox (11) / Chromium (11) | PASS | `911f138c…` / `acc50d7e…` |
| `firefox-SHUTDOWN` / `chromium-SHUTDOWN` | PASS | `b766c513…` / `b766c513…` |
| `firefox-serial` / `chromium-serial` | PASS | `b97f9855…` / `138bba08…` |

Сырые логи, XML, оба результатных каталога, кеш `REBUILT`, подготовленный
образ, запись источника кеша, `browser.sha256`, `PREP-SHUTDOWN.json`, манифесты и
`identity.json`/`TREE.json` сохранены локально. Кеш остаётся в частном
каталоге с правами 0400 и будет использован следующим этапом. В публикацию
не включены пути хоста и гостя, служебные записи и параметры подготовительного
окружения, идентификаторы загрузки, адреса/URL, cookies, настройки, образы,
скриншоты, исходные логи, XML и архивы.

## Вывод

Восстановление окружения выполнено штатно: контракты 29/29, `LOCATE=MISSING`
→ подготовка → `SEAL=REBUILT`, новые суммы кеша `7ae7f78f…`/`009d95ba…`.
Обе браузерные VM прошли по две роли и две ширины: Firefox — 109/122 с,
Chromium — 77/84 с; аудит `SESSIONS=2 VIEWPORTS=4` — PASS, очистка 0/0,
манифесты 11+11 и выключение — PASS. Вместе с принятыми ранее четырьмя
Qt-сессиями автоматическая приёмка — **8/8 PASS**. `UI_MANUAL=BLOCKED`,
архив/нативная сборка и хостовые действия — `SKIPPED`, живые проверки —
`NOT_RUN`; рабочая конфигурация и шлюз не затрагивались.
