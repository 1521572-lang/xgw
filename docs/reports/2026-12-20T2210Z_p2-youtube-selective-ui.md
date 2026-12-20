# ThinkCentre · P2 · YouTube через zapret2 при включённом VPN

Кандидат `c4e8f76e` делает основным действием раздела zapret2 кнопку «YouTube через
zapret2 + VPN»: после подтверждения она отправляет один запрос `zapret2/mode` с
`mode=selective` и текущим `expected`, сохраняя основной выход через VPN подписок,
прямые исключения и приоритеты правил устройств и пула. «Весь шлюз без VPN»
(`standalone`) и импортированный ALT9 вынесены в дополнительные режимы и не открывают
прямой путь при обычной настройке. Проверка выполнена только на фикстурах и локальной
имитации панели: **`NODE` 61/61**, **`TARGET` 13/13**, **`X11` 4/4** (обе темы),
**`ROUTES` 202/202**, **`PANEL` 261/261**, **`QT` 196/196**; на родителе ожидаемо
воспроизведён прежний экран (`BASELINE` 1 failed: первая кнопка режима —
«zapret2 без VPN»). Firefox и Chromium прошли локальную страницу в тёмной теме
1280×800 и светлой 390×800; в обоих браузерах после подтверждения отправлен ровно
один POST `{"mode":"selective","expected":"fixture"}`, а открытие, раскрытие
дополнительных режимов и отмена запросов не отправляли. **`APPLY=SKIPPED`**:
перехват не включался, обработчики пакетов не запускались, реальные сайты, подписки и
API шлюза не затрагивались; рабочая установка и настройки не менялись. Это не проверка
воспроизведения видео: подтверждены только конфигурация, правила и поведение
интерфейса.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-youtube-selective-ui-2026-12-20-c4e8f76e` |
| SHA ТЗ (коммит публикации карточки и бандла) | `6ee206be2d8fbdfbfa924566787448ec450b80a6`; SHA-256 карточки `0b90c47909e486cede904f00f060b8b0f2f2dff38bf732548d61ce08021964c2` |
| Предыдущий отчёт (принятый архив FreePool) | `9625ed31d6a4b9a08c1908adb22d47ca716e9bcb` — `2026-12-20T1935Z_p1-freepool-reply-latency-release.md` |
| Кандидат | `c4e8f76e3e536b2b32fd5c73147cced8ee62f3c3` |
| Родитель и предок бандла | `40531735ac6269e694b0eb2d57f9882828d269a2` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/youtube-selective-ui-20261220` — `list-heads` = кандидат |
| SHA-256 бандла | `9754d5ca5d7a8c3f6f99c3dea35ba33c7d1a436d6b746774f7514a94304dfc52` — `sha256sum --strict -c` OK, `bundle verify` OK, `FETCH_HEAD` = кандидат |
| SHA-256 candidate.tar | `558f59e6047e280b021ae280266bced73868393d0bfb01de2c5180e5f71da10f` |
| SHA-256 parent.tar | `46ca1ef1f4529b544af2716cc7e23046248dcc43ea60f7e053363cddbf58eb08` |
| Изменённые файлы | 12 ожидаемых: `src/xgw/gui/{operations,zapret2}.py`, `src/xgw/ui/zapret2.{css,html,js}`, `src/xgw/watch/zapret2_{control,management}.py`, `tests/test_{gui_qt,vpn_ui_dashboard,zapret2,zapret2_panel}.py`, `tests/test_zapret2_web_refresh.cjs`; состав совпал с карточкой |
| Кеш Qt | `unit-qt-base.qcow2` SHA-256 `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены; созданы отдельные `trial.qcow2` |
| Принятый Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после всех выключений |
| Кеш браузеров | `browser-base.qcow2` SHA-256 `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`; `browser-base.json` SHA-256 `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`; Playwright `1.66.0`; созданы отдельные overlay для Firefox и Chromium |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Node.js `v24.22.3`; гости Qt: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; гости браузеров: Ubuntu 24.04.5 LTS, Playwright 1.66.0 |
| `boot_id` | основной Qt-гость `7064a365-7215-4970-95f6-fcb7d3d7f031`; повторный QT-гость `8918b050-0020-47dc-93ac-eaf19a84f5c4`; Firefox `b760d392-3cf5-48e1-b5ee-354f4cd9a99f`; Chromium `3fac9168-db4d-4d5a-a3ad-f815ad5a1f79` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ `6ee206be`; `previous` и `ee1bc6e6` — предки ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = `40531735`; список изменённых путей совпал с 12 ожидаемыми; `candidate.tar` и `parent.tar` сверены; кеш Qt и принятый qcow2 сверены; созданы overlay `trial.qcow2`; `sources.sha256` проверен |
| `CACHE` | **PASS** | кеш Qt (`unit-qt-base.qcow2`, `unit-qt-environment.txt`, `unit-qt-base.json`) и кеш браузеров (`browser-base.qcow2` `41128ebe…`, `browser-base.json` `f3e284…`) сверены до запуска и после всех выключений; принятый qcow2 `b87f0ac5…` не изменился; созданы отдельные overlay для Qt, QT-повтора, Firefox и Chromium; в браузерных гостях `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; в Qt-гостях `ENVIRONMENT=PASS` |
| `NODE` | **PASS** | на хосте: `tests/test_panel_reads_web.cjs` и `tests/test_zapret2_web_refresh.cjs` — **61 test, 61 pass, 0 fail, 0 skipped**, 1040,59 мс; `NODE RC=0`; Node.js `v24.22.3` |
| `BASELINE` | **PASS (воспроизведение)** | на родителе `40531735` с тестовым файлом кандидата: **1 failed** (26,35 с), RC=1. Первая кнопка прежнего экрана — «zapret2 без VPN»; старый `mode` отдаёт четыре кнопки (`zapret2 без VPN`, `Сравнить с VPN`, `Включить для доменов`, `Выключить zapret2`), новый тест ожидает две (`primary`, `off`), поэтому падает на распаковке `primary, off = ...buttons`: `ValueError: too many values to unpack (expected 2)` (`tests/test_gui_qt.py:500`). Других сценариев в BASELINE не было; отказ ожидаемый и подтверждает различие ревизий |
| `TARGET` | **PASS** | **13 passed, 0 failed, 0 skipped** (31,09 с), RC=0; offscreen; обе темы встроенной страницы; первичная кнопка, подтверждение и один POST `zapret2/mode` с `mode=selective` и текущим `expected`; отсутствие запросов при открытии, раскрытии, отмене и при смене ревизии во время подтверждения; блокеры, бюджет, ALT9 и пресеты проверены |
| `X11` | **PASS** | **4 passed, 0 failed, 0 skipped** (30,68 с), RC=0; `xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --`; те же primary/presets/embedded-сценарии, обе темы |
| `ROUTES` | **PASS** | **202 passed, 0 failed, 0 skipped** (53,08 с), RC=0: `tests/test_zapret2.py`, `tests/test_zapret2_management.py`, `tests/test_zapret2_panel.py`; область `youtube.com` + `googlevideo.com`, бюджет/срок/несовместимый профиль, приоритеты правил и снятие выборочного правила при отказе |
| `PANEL` | **PASS** | **261 passed, 0 failed, 0 skipped** (461,40 с), RC=0: `tests/test_panel.py` |
| `QT` | **PASS (повтор в отдельном госте)** | основной гость: QT-группа прервана штатным `timeout 30m` после 126 из 196 тестов (все завершившиеся — passed); отдельный одноразовый гость с тем же кешем и входами: **196 passed, 0 failed, 0 skipped**, 2478,66 с (0:41:18), RC=0; `ENVIRONMENT=PASS`, `PACKAGES=PASS`, `RUNTIME=PASS` |
| `FIREFOX` | **PASS** | Firefox из принятого кеша: `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; тёмная тема 1280×800 и светлая 390×800 — PASS; один POST `{"mode":"selective","expected":"fixture"}` после подтверждения; отмена и раскрытие без POST; 0 JS-ошибок; `BROWSER_firefox RC=0`; гость выключен штатно |
| `CHROMIUM` | **PASS** | Chromium из принятого кеша: `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; тёмная тема 1280×800 и светлая 390×800 — PASS; тот же единственный POST; отмена и раскрытие без POST; 0 JS-ошибок; `BROWSER_chromium RC=0`; гость выключен штатно |
| `SHUTDOWN` | **PASS** | все четыре одноразовых гостя (основной Qt, QT-повтор, Firefox, Chromium): один `sudo -n systemctl poweroff`, QEMU RC=0, помощник `noble_vm_shutdown.py` — `state=PASS`, `guest_power_down=true`, `reasons=[]`; `qemu-img check` — 0 ошибок у каждого overlay (основной Qt: 1,24 % allocated, 24,45 % fragmented; QT-повтор: 1,82 % / 19,62 %; Firefox: 0,60 % / 19,78 %; Chromium: 0,43 % / 15,35 %); окна QEMU: основной Qt 20:49:05–21:33:49, QT-повтор 21:24:23–22:09:33, Firefox 20:53:59–20:58:47, Chromium 20:59:00–21:02:45 UTC; исходный qcow2 и кеши не изменились |
| `CLEANUP` | **PASS** | Firefox и Chromium: процессы браузеров/Playwright/pytest/Xvfb — 0, временные каталоги удалены, `WORKDIR_REMOVED=1`, `inputs` сверены до и после; QT-повтор: `WORKDIR_REMOVED=1`, `FINAL_INPUT_SHA_RC=0`; основной Qt-гость: процессов Xvfb/pytest/тестов — 0, XGW отсутствует, но из-за тайм-аута QT его рабочий каталог остался в одноразовом overlay (`WORKDIR_REMOVED=0`, `LEFTOVER_TMP_DIRS=1`); после проверки все overlay, seed, диски и pin-каталог удалены |
| `APPLY` | **SKIPPED** | перехват не включался, обработчики пакетов и реальные соединения не запускались; рабочая установка, настройки и шлюз не менялись; проверка только на фикстурах |

`REGRESSION_RC` основного Qt-гостя равен 1 только из-за тайм-аута QT-группы: все
остальные завершившиеся в нём тесты прошли (BASELINE 1 ожидаемый отказ, TARGET 13/13,
X11 4/4, ROUTES 202/202, PANEL 261/261, QT 126/196 до остановки — все 126 passed).

## Что подтверждено в Qt и правилах

- **Первичное действие.** В `TARGET` и `X11` кнопка `mode` — «YouTube через zapret2 + VPN»
  (`objectName=primary`, доступное имя совпадает, подсказка упоминает домашний IP,
  описание — VPN-серверы подписок); `more` скрывает дополнительные режимы. Открытие
  страницы, раскрытие `more`, отмена в диалоге и смена `config_key` запросов не
  отправляют. После подтверждения отправляется ровно один `zapret2/mode` с
  `mode=selective` и текущим `expected`; при смене ревизии во время подтверждения запрос не отправляется, а после обновления состояния используется новый `expected`.
  При блокере `selective` кнопка становится «Домены через zapret2 + VPN» и
  отключается; `standalone` доступен только в дополнительных режимах и отправляет
  `mode=standalone`; возврат к VPN — `mode=off`. Во время работы задания и при
  устаревшем снимке действия отключены.
- **Пресеты YouTube.** `use_youtube`/`use_page` меняют только черновик, не отправляя
  запрос; без сохранённых проверок `accept` не закрывает диалог; `clear_urls` отключает
  страницу; отмена сохраняет исходные домены. Пресеты скрыты, пока не включена
  HTTPS-проверка.
- **Область и приоритеты.** `youtube_scope=true` только когда настроены оба домена
  (`youtube.com` и `googlevideo.com`) — в любом порядке; при одном домене или
  постороннем домене — `false`, и обычная подпись/маршрут не выдаются за YouTube.
  Правило selective ставится после существующих source/direct-правил и до
  балансировщика YouTube; общий балансировщик подписки и прежние правила сохраняются
  без изменений. `transport`-проверка докладывает только HTTPS-доступность,
  `playback=not_tested`.
- **Блокеры и отказ.** Пустой/просроченный адрес, нехватка бюджета, истёкший CDN-срок
  и несовместимый профиль (в том числе импортированный ALT9 в selective) не открывают
  прямой путь; ALT9 остаётся доступен только для «весь шлюз без VPN» и не предлагается
  обычным выбором. При отказе выборочное правило снимается: контроллер закрывает gate и
  убирает прямой маршрут до запуска VPN-контроля, после чего фиксирует `fallback` и не
  повторяет проверку без нового условия. `tests/test_zapret2.py` и
  `tests/test_zapret2_management.py` покрывают эти ветви (202 теста в `ROUTES`).
- **Встроенная страница.** В `TARGET` и `X11` обе темы (`dark`, `light`) открывают
  страницу zapret2, показывают заголовок, первичную кнопку и скрытые дополнительные
  режимы, а обновление состояния сохраняет открытую страницу и её состояние.
- **Веб-страница на фикстуре.** В Firefox и Chromium локальная страница `https://xgw.invalid`
  с имитацией `/api/zapret2/overview` и `/api/zapret2/mode` проверена в двух темах и
  ширинах. Открытие и раскрытие не отправляют POST; отмена `standalone` показывает
  предупреждение про «весь шлюз» и «без VPN» и не отправляет запрос; отмена основной
  кнопки показывает предупреждение про VPN-серверы подписок и не отправляет запрос;
  подтверждение отправляет `[("/api/zapret2/mode", {"mode": "selective", "expected": "fixture"})]`.
- **Границы проверки.** Реальные сайты, подписки, API шлюза, пакетная обработка и
  воспроизведение видео не проверялись и не запускались. Все проверки — на фикстурах,
  локальной имитации и `systemd-detect-virt`-гостях без сети (`-nic none`, только `lo`).

## Изоляция и сохранность

Qt-гости загружены из дочерних overlay принятого кеша Qt; браузерные — из дочерних
overlay `browser-base.qcow2` (`41128ebe…`). Везде `-nic none`, только `lo`; входной
диск (candidate.tar, parent.tar, sources.sha256) подключён `readonly=on` и смонтирован
`ro,noatime`; `sources.sha256` сверялся до и после. Принятый qcow2 и кеши до/после не
изменились; после выключения каждого гостя `qemu-img check` не нашёл ошибок. Временные
диски, seed, overlay, распакованные исходники и pin-каталог удалены; локально оставлены
отчёты, журналы, JUnit и JSON проверок. Рабочий шлюз не изменялся — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `c4e8f76e` проходит проверку YouTube-selective как основного действия:
`NODE` 61/61, `TARGET` 13/13, `X11` 4/4 (обе темы), `ROUTES` 202/202, `PANEL` 261/261,
`QT` 196/196; на родителе воспроизведён прежний экран (1 ожидаемый отказ). Firefox и
Chromium подтвердили единственный POST `mode=selective` с текущим `expected` и
отсутствие запросов при открытии, раскрытии и отмене. Все четыре гостя выключены штатно,
временные overlay и seed удалены, входы и журналы сверены; `APPLY=SKIPPED`. Итог — **`PASS`**.
