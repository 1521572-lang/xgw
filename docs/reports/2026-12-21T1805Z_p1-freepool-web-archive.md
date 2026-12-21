# ThinkCentre · P1 · Linux-архив с фильтром «Отвечают» в веб-панели

Сборка, воспроизводимость и новая поставка проверены: обе независимые сборки
совпали (`8d80e276…`, 2 213 829 байт, `766` членов), отличия от принятого
архива `7925cdf1…` — ровно три веб-файла (`app.css`, `app.js`, `index.html`),
от v0.2.0 — 14 файлов; `PACKED_NODE` **66/66**; `TARGET` **29/29**;
`BUILD_CONTRACT` **33/33**; `PACKED_PANEL` **18/18** с `ARCHIVE=PASS`,
`MANIFEST=MATCH FILES=636`, `PACKED_PANEL_BYTES=MATCH FILES=2`,
`IMPORTS=INSTALLED_PREFIX`; Firefox и Chromium на установленном из архива
префиксе прошли по **8/8 контролей** и **10/10 сценариев кандидата**.
Однако **`REGRESSION` — 4 passed, 5 skipped**: в принятом окружении гостя
отсутствует `qemu-img`, поэтому пять тестов `tests/test_noble_browser_image.py`
пропущены с причиной `qemu-img is required`, а `PANEL_AUDIT` и общий RC гостя
панели — **FAIL**. Карточка требует `REGRESSION` 9/9 без пропусков; **итог
проверки — FAIL** из-за отсутствия обязательного тестового инструмента в
принятой среде, при этом все проверки кода, сборки, архива, панели и обоих
браузеров прошли. `HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; установка, слияние, тег и выпуск не
выполнялись, рабочий шлюз не менялся; `SYSTEMD_RELOAD_PENDING` остаётся
открытым.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-web-archive-2026-12-21-bcb802ca` |
| SHA ТЗ (коммит карточки и бандла) | `9ff3e9f790e011c04fe81c125a12bbbb164da36d` |
| Отчёт и ТЗ R3 | `ab5d12ce9ee4a11f9d5e2bd9e33b2eeda8f49b97` (`2026-12-21T1645Z_p2-freepool-web-replies-r3.md`, SHA-256 `5ed8b3cf7473833f43b971c43cdc1c7c8355402a49f73c238179846542314860`) и `0cd5f8ba3d94e19771016f96f03df783c262b952`; отметка о приёмке `5ad5c8ede10bf7ec25489dfebc947628a14557ad` |
| Кандидат проверки | `bcb802ca4678ee87d10c05cf91ba3ee2e4a75764` |
| Принятый код, родитель и предок бандла | `09a60efbe699b73be3785b60a2a52d975f04055b` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/freepool-web-archive-20261221`; `f08d8a8b62fa61d0f6df9a794361ebdcfd12d39354fffef4c8fc57c7ee419cf2` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9`; изменены 4 файла: `docs/helpers/release_archive_delta.py`, `docs/helpers/release_archive_web.py`, `tests/test_release_archive_delta.py`, `tests/test_release_archive_web.py`; SHA-256 остальных модулей и файлов из `modules.sha256` совпали |
| База сравнения | `a25e235f6ffe66ff9d935928684194a5c3382c75`, SHA-256 `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6`, 2 212 910 байт; отчёт и ТЗ `43812c80063433bc578274d2d8ac5ba72b51b222` и `c3b551e497cf6ebfaadbff23b708bcfb308ee2b3` |
| Архив v0.2.0 | `30bff0adb238e87b833bdc267fc7cb5741235d5e`, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байт |
| Новая поставка | два совпавших архива `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`: SHA-256 `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389`, 2 213 829 байт; SHA-256 файла `.sha256` `8081f60c770c991d84a9a79d03cee71523fba1aab4ebb612dde56fbf161ac878` |
| Контроли FreePool | подсказки `634390bc…` · `b89fb012b25f619e2deb305c76c3f58243ef67e7687183d95cbb966c0e4c75c6`; фильтр `7c003751…` · `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9`; устройства `e68c5aec…` · `4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa`; вкладки `3813c835…` · `8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd`; списки `096cc5a1…` · `796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26`; диалоги `9607f12a…` · `2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c` |
| Исходный Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Кеш браузеров | `browser-base.qcow2` `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`; `browser-base.json` `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`; Playwright `1.66.0` |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Node.js `v24.22.3`, GCC `13.3.0-6ubuntu2~24.04.2`, glibc `2.39-0ubuntu8.13`; libs: lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3; Firefox `162.0`, Chromium `160.0.8195.19`, Playwright `1.66.0`; `boot_id` в каждом госте до/после совпал, значения не публикуются |
| Окна VM | панель 17:14:10–17:23:28Z (9 мин 18 с; старт гостя 17:16:08Z); Firefox (повтор) 17:38:36–17:47:17Z (8 мин 41 с; старт 17:40:26Z); Chromium 17:50:07–17:56:11Z (6 мин 04 с; старт 17:51:42Z) |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт R3 — предок ТЗ, его родитель `0cd5f8ba…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `09a60efb…`; `git archive` родителя `ef4b8856…`; изменены ровно 4 файла; SHA-256 модулей и файлов совпали; `candidate.tar`, шесть baseline-архивов, `sources.sha256`, `archive.sha256`, `unit-qt-environment.txt`, принятый qcow2, кеш Qt и кеш браузеров сверены; оверлеи созданы из кешей |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `TOOLCHAIN` | **PASS** | Ubuntu 24.04 x86_64; `cc`, `make`, `pkg-config`; GCC `13.3.0-6ubuntu2~24.04.2`; glibc `2.39-0ubuntu8.13` во всех трёх пакетах; версии lua/libnetfilter_queue/libnfnetlink/libmnl/libcap/zlib получены; `TOOLCHAIN=PASS` |
| `BUILD_NATIVE` | **PASS** | две отдельные распаковки `candidate.tar` и сборки `packaging/build_release.py` с разными `umask` (077 и 022) прошли; каждая сверила свой `.sha256`; `BUILD_NATIVE=PASS` |
| `REPRODUCIBLE` | **PASS** | архивы двух сборок побайтно совпали (`cmp`), SHA-256 обоих `8d80e276…`, размер обоих 2 213 829 байт, `.sha256` совпали; `REPRODUCIBLE=PASS` |
| `ARCHIVE_DELTA` | **PASS** | `PANEL`: `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=3`, изменены только `app.css`, `app.js`, `index.html`; `V020`: `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=14`; точные пути/порядок/метаданные, совпадение изменённых файлов с закреплёнными исходниками, сохранность `nfqws2`, `bundle.json` и остальных членов подтверждены; `previous.sha256` повторно сверен |
| `PACKED_NODE` | **PASS** | Node-тесты на веб-ресурсах, распакованных **из архива** (плюс закреплённый `android/.../app.js` отдельно): **66 tests, 66 pass, 0 fail, 0 skipped, 0 todo**, 1465,20 мс, Node `v24.22.3`, RC=0; `src/xgw/ui/*` совпали с `modules.sha256`; четыре `FreePool replies` и `FreePool tips reopen` прошли; `PACKED_NODE RC=0` |
| `TARGET` | **PASS** | в госте панели: **29 passed** (17 сравнений дельты + 12 проверок запуска браузеров), 0 failed/errors/skipped, 4,86 с, RC=0. Подтверждены: обнаружение подмены SHA-256/SHA-256 базы, расхождения с исходниками, лишнего/пропавшего изменения, изменения метаданных (mode/owner/pax), типа ссылки, порядка и повторов, недопустимого пути, несовпадения списка изменённых файлов; раздельная и совместная передача двух каталогов FreePool, запуск без них, изоляция импортов и установленный префикс; `TARGET RC=0`, `TARGET.xml` 29/0/0/0 |
| `REGRESSION` | **FAIL** | **4 passed, 5 skipped**, 0 failed/errors, 7,33 с, RC=0; `tests/test_noble_vm_shutdown.py` — 4 passed; `tests/test_noble_browser_image.py` — 5 skipped: `qemu-img is required` (строки 22, 45 ×3, 61). В принятом окружении гостя `qemu-img` отсутствует (`shutil.which("qemu-img") is None`; `qemu-utils` нет в инвентаре `unit-qt-environment.txt`); карточка требует 9/9 без пропусков |
| `BUILD_CONTRACT` | **PASS** | **33 passed**, 0 failed/errors/skipped, 258,28 с (0:04:18), RC=0 |
| `PACKED_PANEL` | **PASS** | **18 passed**, 32,58 с, RC=0; `ARCHIVE=PASS SHA256=8d80e276…`; `MANIFEST=MATCH FILES=636`; `PACKED_PANEL_BYTES=MATCH FILES=2`; `PACKED_PANEL=PASS CASES=18`; `IMPORTS=INSTALLED_PREFIX`; полный цикл Qt не повторялся, байты относительно `7925cdf1…` не менялись |
| `AUDIT` | **FAIL** | аудит гостя панели: `TARGET 29/29 PASS`, `REGRESSION 9: passed 4, skipped 5, EXPECTED=9 FAIL`, `BUILD-CONTRACT 33/33 PASS`, `packed-panel/PACKED_PANEL 18/18 PASS`; все пять маркеров `ARCHIVE`/`MANIFEST`/`PACKED_PANEL_BYTES`/`PACKED_PANEL`/`IMPORTS` PASS; `PANEL_AUDIT=FAIL`, `AUDIT RC=1`, `GUEST_CHECK_RC=1` |
| `OFFLINE_GUEST` | **PASS** | во всех трёх гостях `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; `OFFLINE_RC=0`; сетевого адаптера нет |
| `ENVIRONMENT` | **PASS** | панель: `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` (`ENV_BEFORE_CMP=0`, `ENV_AFTER_CMP=0`, RC=0); браузеры: `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` (venv, кеш браузеров, только `lo`); входы сверены после каждого гостя (`INPUTS_AFTER_RC=0`) |
| `FIREFOX` | **PASS** | Firefox `162.0`, установленный из архива: `ARCHIVE=PASS SHA256=8d80e276…`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`; **8/8 контролей** и **10/10 сценариев**; `POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES`, `POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS`, `POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN`, `POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS POOL_READS=1 NO_WRITES=PASS`; `CASES=18 BASELINE_ASSETS=8`, `MARKERS=PASS CONTROLS=8 CANDIDATE_CASES=10`; `BROWSER_firefox RC=0`, `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.36`; браузерный сценарий ≈281 с |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, установленный из архива: те же `ARCHIVE`/`MANIFEST`/`INSTALLED_ASSETS=10`/`IMPORTS=INSTALLED_PREFIX`/`SERVED_ASSETS=8`; **8/8 контролей** и **10/10 сценариев**; те же маркеры `POOL_REPLIES…`, `POOL_TOOLTIP…`; `CASES=18 BASELINE_ASSETS=8`, `MARKERS=PASS CONTROLS=8 CANDIDATE_CASES=10`; `BROWSER_chromium RC=0`, `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.02`; браузерный сценарий ≈140 с |
| `CLEANUP` | **PASS** | панель: рабочих процессов и временных каталогов 0, `WORKDIR_REMOVED=1`, `LEFTOVER_PROCESSES=0`, `LEFTOVER_TMP_DIRS=0`; Firefox (повтор) и Chromium: `CLEANUP_FIRST=0 CLEANUP_FINAL=0`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `OUTPUT_EMPTY=1`; признаков установки XGW нет |
| `SHUTDOWN` | **PASS** | все три гостя выключены одним `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок (панель 1,83 % allocated / 19,70 % fragmented / end offset 393 084 928; Firefox 1,01 % / 20,84 % / 217 513 984; Chromium 0,64 % / 22,74 % / 138 346 496); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; журналы/образы/кеши/входы и прежние архивы сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостей (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, секретам, службам, журналам и копии для отката на хосте не выполнялись |
| `APPLY` | **SKIPPED** | установка, слияние, тег, выпуск и изменение рабочего шлюза не выполнялись; системная репетиция обновления/отката не запускалась |

## Сборка, состав и оба контроля FreePool

Обе сборки из отдельных распаковок с `umask 077` и `umask 022` дали один и тот
же архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` SHA-256
`8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389`, 2 213 829
байт. В каждом архиве 766 членов. Относительно принятого `7925cdf1…` изменены
только `src/xgw/ui/app.css`, `src/xgw/ui/app.js`, `src/xgw/ui/index.html`
(`ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=3`); относительно v0.2.0 — 14 файлов
(`ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=14`), в том числе эти три, обработчики
панели/FreePool, `vpn_ui/xgw/catalog.py` и `sidebar.py`; `nfqws2`, `bundle.json`,
порядок, пути и метаданные остальных членов сохранены. Обе сборки и их суммы
сохранены отдельно.

Node на веб-ресурсах из архива — **66/66**: четыре `FreePool replies` и новый
`FreePool tips reopen on keyboard entry after Escape dismissed a hovered
neighbour` прошли; Android-проверка получила только закреплённый файл
мобильного клиента и в состав Linux-архива не отнесена.

В браузерах на установленном из архива префиксе подтверждены **оба контроля
FreePool** и все прежние: без фильтра `7c003751` —
`POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES`; до исправления подсказок
`634390bc` — `POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN`; на
кандидате — `POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS
MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS` и
`POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS POOL_READS=1
NO_WRITES=PASS`. Каждый из 8 контролей побайтно сверил три ответа
(`index.html`, `app.js`, `app.css`): без фильтра — `cd03f142…`, `57bc6868…`,
`9b31d20a…`; до исправления подсказок — `c1828d0d…`, `a35b3bc1…`, `57af2e0d…`.
Наблюдаемые переходы списка: три отвечающих сервера из шести, порядок задержек
`12`, `23`, `40` мс, Xray заменяет `99 мс` на `23 мс`, скорость `17 Мбит/с`
только у измеренного участника, у сервера без допуска нет «Выбрать», явный
отказ перекрывает прошлую успешную пробу; «Пробел» открывает «Все» (6 строк,
2 источника), очередь скрыта до раскрытия, мышь возвращает «Отвечают», после
сдвига на секунду остаётся один ответ, фокус возвращается к вкладке; в каждом
из `check_pool_replies` и `check_pool_tooltip_focus` на кандидате ровно один
`GET /api/pool`, без POST/записей/ошибок. Оба браузера подтвердили
`IMPORTS=INSTALLED_PREFIX` (запуск из установленного префикса, не из исходников)
и `SERVED_ASSETS=PASS FILES=8`.

## Причина FAIL: `REGRESSION` 4/9 и отсутствие `qemu-img`

В госте панели `REGRESSION` собрал 9 тестов:
`tests/test_noble_browser_image.py` — **5 skipped** (`qemu-img is required`,
строки 22, 45 ×3, 61), `tests/test_noble_vm_shutdown.py` — **4 passed**;
итого 4 passed, 5 skipped, 0 failed, 0 errors, 7,33 с, RC=0. `qemu-img` в
принятом образе/кеше Qt отсутствует: `shutil.which("qemu-img") is None`, пакета
`qemu-utils` нет в `unit-qt-environment.txt` (1 051 запись). Сеть в госте
отключена, установка пакетов не выполнялась; принятая среда не изменялась.
Аудит зафиксировал `JUNIT REGRESSION TOTAL=9 PASSED=4 FAILED=0 SKIPPED=5
EXPECTED=9 FAIL`, `PANEL_AUDIT=FAIL`, `AUDIT RC=1`, `GUEST_CHECK_RC=1`.
Остальные проверки панели прошли: `TARGET` 29/29, `BUILD_CONTRACT` 33/33,
`PACKED_PANEL` 18/18 и все маркеры. Это не отказ кода кандидата и не отказ
сборки/архива, а невыполненное требование карточки «`REGRESSION` 9/9 без
пропусков» из-за отсутствия тестового инструмента в принятом окружении; без
устранения этого несоответствия приёмка неполна — **FAIL**. Повторный запуск
`REGRESSION` не выполнялся.

## Отклонение в контрольной обвязке Firefox (раскрыто)

Первый запуск Firefox (17:25–17:34Z) прошёл **все** браузерные проверки: 8/8
контролей, 10/10 сценариев, `CASES=18 BASELINE_ASSETS=8`,
`MARKERS=PASS CONTROLS=8 CANDIDATE_CASES=10`, `IMPORTS=INSTALLED_PREFIX`,
`SERVED_ASSETS=PASS FILES=8`, `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.08`,
`BROWSER_firefox RC=0`, `MARKERS_firefox RC=0`, `CLEANUP_firefox RC=0`, рабочих
процессов 0, рабочий каталог удалён. Однако общий `GUEST_CHECK_RC` был 1:
наша проверка остатков временных каталогов искала слишком широкий шаблон
`xgw-*` и посчитала постоянный корень кеша браузеров (`xgw-browser-reuse-…`),
а не временный каталог задания (`WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=1`).
Шаблон исправлен на временные каталоги задания (`xgw-browser-pool.*`,
`release-web-*`); Firefox перезапущен на свежем оверлее и свежем share-диске с
тем же закреплённым кешем и входом; повтор (17:38–17:47Z) дал полный PASS с
`GUEST_CHECK_RC=0`, `LEFTOVER_TMP_DIRS=0`. Артефакты первого запуска сохранены
отдельно (`firefox-run1`, серийный журнал `dc5ea025…`); ни одна браузерная
проверка или контроль при этом не менялись. Это единственная перепроверка
браузерной фазы; `REGRESSION` панели не перепроверялся.

## Завершение, очистка и сохранность

Гости запущены по очереди с `-nic none` (только `lo`), входной диск —
`readonly=on`, `ro,noatime`; `OFFLINE_GUEST=PASS`; входы после каждого гостя
совпали; принятый qcow2, кеш Qt, кеш браузеров, прежние архивы `7925cdf1…` и
`ae5c6b30…` и JUnit/артефакты панели не изменились. `boot_id` в каждом госте
до/после совпал (значения не публикуются). Все три `SHUTDOWN` — PASS,
`qemu-img check` — 0 ошибок; журналы, `MARKERS`, `CLEANUP`, образы и кеши
сверены; рабочих процессов браузеров/Playwright/Qt и временных каталогов
задания нет; признаков установки XGW в гостях нет. Временные диски, seed-ISO,
оверлеи, pin-каталог и распакованные каталоги удалены; обе новые сборки, их
суммы, логи, JUnit, `DELTA`, `PACKED-NODE` и исходники сохранены локально
отдельно от прежних архивов. На хосте `sudo`, `renice`/`chrt`, команды systemd и
обращения к рабочему шлюзу не выполнялись; нарушений границы нет.

## FINAL_DIGESTS

- Новая поставка: `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389`
  (2 213 829 байт, обе сборки); `.sha256`
  `8081f60c770c991d84a9a79d03cee71523fba1aab4ebb612dde56fbf161ac878`.
- Принятый qcow2: `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`;
  кеш браузеров: `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`,
  `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`;
  кеш Qt: `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`,
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`,
  `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253`.
- Архивы: `candidate.tar`
  `e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9`;
  `tooltip-baseline.tar` `b89fb012…`; `replies-baseline.tar`
  `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9`;
  `device-baseline.tar` `4a365abb…`; `keyboard-baseline.tar` `8552ec7b…`;
  `list-baseline.tar` `796ac8a0…`; `dialog-baseline.tar` `2606103d…`;
  база сравнения `7925cdf1…`; v0.2.0 `ae5c6b30…`.
- Node: `PACKED-NODE.log` `90e64993d32ee1144b5320ea8dcbcdff64b4b2fd6fe84693906b4d82ad2d75ee`.
- Панель JUnit: `TARGET.xml` `9c7a1a593641f8b6bef4f56706bc6968ea54511a530b80391bea6f6aac65bf0e`;
  `REGRESSION.xml` `accb147773417786a3c7a9df5a85d138aeb5e01cf2a8052cffb2b5b317afd644`;
  `BUILD-CONTRACT.xml` `6ff1be7eb04ad47785d8efcd59aae87bcdd6647fe864f47d2fc7f7f4fa2d7b66`;
  `PACKED_PANEL.xml` `d8aae5344b0a96a47aabc1692f568543ddf1de05ea02c1a844fd6bfaf987d33d`.
- Панель логи: `TARGET.log` `ca34a5d6…`; `REGRESSION.log` `ba82e0dd…`;
  `BUILD-CONTRACT.log` `07eaf7bc…`; `PACKED-PANEL.log` `c3dce208…`;
  `PACKED_PANEL.log` `f414b8ee…`; `AUDIT.log` `b7e18f36…`.
- Браузеры: Firefox `BROWSER-firefox.log` `88060c7b5ff6bac6c9eacdcff56a6e1b9c01a8e24498f18c7188501aff151c8d`,
  `CLEANUP-firefox.log` `39b801ba…`, `MARKERS-firefox.log` `4b7ff254…`;
  Chromium `BROWSER-chromium.log` `b5705c97d75b8f533040fea6d084adf8356c39ddcbf17258a0cdcb2ed4615096`,
  `CLEANUP-chromium.log` `f17ddb97…`, `MARKERS-chromium.log` `4b7ff254…`.
- Последовательные журналы: панель `4d8b514c…`; Firefox (повтор) `b0e7714b…`;
  Chromium `88bf3ee8…`; первый Firefox `dc5ea025…` (сохранён отдельно).
- `IMAGE-CHECK`: панель `6defe125…`; Firefox `34737a16…`; Chromium `669d4b82…`;
  `SHUTDOWN-*.json` все `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305`;
  `target-heads.txt` (обе головы `30bff0ad…`), `previous.sha256`, `changed-files.txt`
  `8b8187cc…`, `sources.sha256` `99f17894…`, `archive.sha256` `8081f60c…`.

## Вывод

**Итог проверки — FAIL** из-за невыполненного требования `REGRESSION` 9/9:
в принятом окружении гостя панели нет `qemu-img`, поэтому 5 тестов
`tests/test_noble_browser_image.py` пропущены (`qemu-img is required`), аудит
панели и `GUEST_CHECK_RC` — FAIL. Все остальные проверки прошли: обе сборки
воспроизводимы (`8d80e276…`, 2 213 829 байт, 766 членов), дельты 3/14 верны,
`PACKED_NODE` 66/66, `TARGET` 29/29, `BUILD_CONTRACT` 33/33, `PACKED_PANEL`
18/18 с `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`,
`PACKED_PANEL_BYTES=MATCH FILES=2` и `IMPORTS=INSTALLED_PREFIX`; Firefox и
Chromium на установленном из архива префиксе прошли 8/8 контролей и 10/10
сценариев, оба контроля FreePool подтверждены, порядок 12/23/40 мс, один GET
без POST; `SHUTDOWN` и `CLEANUP` всех гостей — PASS. Первый запуск Firefox с
ложным срабатыванием нашей проверки временных каталогов раскрыт и перепроверён
на исправленной обвязке; `REGRESSION` не перепроверялся. `APPLY=SKIPPED`,
установка/слияние/выпуск не выполнялись, рабочий шлюз и прежние архивы не
затронуты; `SYSTEMD_RELOAD_PENDING` остаётся открытым.
