# ThinkCentre · P1 · Linux-архив с исправлением фокуса устройств и записей

Сборка двух Linux-архивов из закреплённого кандидата `210c3f9b` и браузерная проверка
панели из временной установки архива в Firefox и Chromium. Обе сборки на ThinkCentre дали
побайтно одинаковый архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` — **2 209 494 байт**,
SHA-256 `2119d502…`; поставляемый код равен принятому исправлению `7a21bb89`, а
относительно предыдущего Linux-архива `ec829c6a` в полезной нагрузке изменены ровно два
файла: `src/xgw/ui/app.js` и `src/xgw/ui/index.html`, оба побайтно совпали с принятым
исходником и с файлами, извлечёнными из архива (`RELEASE_UI=PASS FILES=2`). Временная
установка подтвердила `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`,
`INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`
и все прежние проверки; Firefox `162.0` и Chromium `160.0.8195.19` прошли сценарий
фокуса устройств и записей: на прежней панели `DEVICE_FOCUS_BASELINE=REPRODUCED
DEVICE_CONTROL=LOST RECORD_LINK=LOST`, на кандидате `DEVICE_FOCUS=PASS SAME_DEVICE=PASS
SAME_RECORD=PASS RECORD_REMOVED=PASS CONTROL_DISABLED=PASS DEVICE_REMOVED=PASS
OUTSIDE_FOCUS=PASS LAN_REMOVED=PASS NO_WRITES=PASS`, а также все сценарии вкладок,
подсказок, FreePool, подписок, диалогов и фокуса списков. `PIN`, `TARGET` 9/9,
`REGRESSION` 9/9, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_UI`, `CACHE`, `FIREFOX`,
`CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` — **PASS**; рабочий
шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-device-focus-release-2026-12-18-210c3f9b` |
| SHA ТЗ (коммит публикации карточки) | `d8e4e4ec4c5d228b948703c2d092629064903c0e` |
| Предыдущий отчёт очереди (02:22 UTC) | `7c31884e8809ec0b84b2fae07d37d33e222b8a8c` — `2026-12-18T0222Z_p2-panel-device-refresh-focus.md`, входит в ТЗ |
| Кандидат | `210c3f9b412e010679c6c2347397439449957ee6` |
| Родитель и предок бандла | `407ad196cc8573ca2ae7ef29da6216da8a27643e` — совпал (`candidate^`) |
| Принятый код исправлений | `7a21bb893faba3b1a7cbb7588fb9a99f38b3b2cb` — `git diff --exit-code 7a21bb89 → 210c3f9b` по `README.md`, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party` — отличий нет |
| Предыдущий Linux-архив | `ec829c6ae5553d2dbee88afa20f347ae82e500c0` — от него в поставке изменены только `src/xgw/ui/app.js` и `src/xgw/ui/index.html` |
| Ветка бандла | `refs/heads/codex/panel-device-focus-release-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `68fb31f2d19c31ce43a268aa48f9169c568d38bdd4bb340adef92ee1a96d5d71` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` — изменены 2 файла: `docs/helpers/release_archive_web.py`, `tests/test_release_archive_web.py` (`b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97`); сверен на хосте и в гостях |
| SHA-256 `app.js` из принятого исходника | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` — совпал с файлом в кандидате, в архиве (`xgw/src/xgw/ui/app.js`) и с принятым исходником |
| SHA-256 `index.html` из принятого исходника | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` — совпал с файлом в кандидате и в архиве (`xgw/src/xgw/ui/index.html`) |
| Новая сборка (обе одинаковы) | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 494 байт**, SHA-256 `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd`; сборки `a` (`umask 077`) и `b` (`umask 022`) совпали `cmp`, `.sha256` каждой сверен |
| Контроль устройств | `e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64`; SHA-256 `device-baseline.tar` `c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753`; сверен |
| Контроль диалогов / вкладок / списков | `9607f12a…` / `3813c835…` / `096cc5a1…`; SHA-256 `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915`, `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf`, `list-baseline.tar` `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1`; сверены |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.qcow2 / browser-base.json | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` / `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` — сверены до запуска и после обоих выключений |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, cc/make/pkg-config; сборка: lua5.4 `5.4.6`, libnetfilter_queue `1.0.5`, libnfnetlink `1.0.2`, libmnl `1.0.5`, libcap `2.66`, zlib `1.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `boot_id`: Firefox `81b7db4d-9c0b-4ae8-be21-c16a600e3bb5`, Chromium `25c72973-041d-41a3-b723-3174efb11beb` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `archive_base`, `device_baseline`, `dialog_baseline`, `keyboard_baseline`, `list_baseline` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_web.py`, `tests/test_release_archive_web.py`; поставляемый код побайтно равен `7a21bb89`; относительно `ec829c6a` изменены только `app.js` и `index.html`, их SHA-256 совпали с закреплёнными; `candidate.tar`, четыре baseline-тар и `sources.sha256` сверены |
| `TARGET` | **PASS** | 9 passed, 0 failed, 0 skipped за 1,81 с (`tests/test_release_archive_web.py`): передача контрольных ресурсов устройств (`--device-focus-baseline`), отдельные лимиты браузерного запуска и прежние контракты |
| `REGRESSION` | **PASS** | 9 passed, 0 failed, 0 skipped за 6,33 с (`tests/test_noble_browser_image.py` 5 + `tests/test_noble_vm_shutdown.py` 4) |
| `BUILD_NATIVE` | **PASS** | две сборки на ThinkCentre из `candidate.tar` (`umask 077` и `022`) с `cc`, `make`, `pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`; каждая собрала ровно один `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 209 494 байт), `.sha256` каждой сверен; `BUILD_NATIVE=PASS` |
| `REPRODUCIBLE` | **PASS** | архивы сборок `a` и `b` совпали `cmp`; SHA-256 обеих — `2119d502…`; `REPRODUCIBLE=PASS`; `archive.sha256` установлен в входы, `RELEASE_SHA256` из лога использован в обоих гостях |
| `RELEASE_UI` | **PASS** | из архива извлечены `xgw/src/xgw/ui/app.js` и `index.html`; оба побайтно совпали с файлами кандидата и с закреплёнными SHA-256 (`57bc6868…`, `cd03f142…`); `RELEASE_UI=PASS FILES=2` |
| `CACHE` | **PASS** | `images.sha256` (принятый qcow2, `browser-base.qcow2`, `browser-base.json`) сверены до запуска; созданы отдельные `trial.qcow2` для Firefox (58 с) и Chromium (52 с); `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` в обоих гостях; входы смонтированы `ro,relatime`, сеть только `lo` |
| `FIREFOX` | **PASS** | Firefox `162.0`, `boot_id` `81b7db4d-9c0b-4ae8-be21-c16a600e3bb5`; `ARCHIVE=PASS SHA256=2119d502…`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`; `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`, `POOL_FOCUS_BASELINE`/`POOL_FOCUS=PASS`, `SUBS_FOCUS_BASELINE`/`SUBS_FOCUS=PASS`, `SOURCE_EDIT_FOCUS_BASELINE`/`SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS_BASELINE`/`SOURCE_LINK_FOCUS=PASS`; **`DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST`**, **`DEVICE_FOCUS=PASS SAME_DEVICE=PASS SAME_RECORD=PASS RECORD_REMOVED=PASS CONTROL_DISABLED=PASS DEVICE_REMOVED=PASS OUTSIDE_FOCUS=PASS LAN_REMOVED=PASS NO_WRITES=PASS`**; `BROWSER_firefox RC=0`; браузерный прогон до PASS ~313,8 с, полный цикл QEMU ~5 мин 36 с, выключение ~8,0 с; `qemu-img check` — 0 ошибок (0,90 % allocated) |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `boot_id` `25c72973-041d-41a3-b723-3174efb11beb`; все те же метки, включая `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`, `DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST` и `DEVICE_FOCUS=PASS … NO_WRITES=PASS`; `BROWSER_chromium RC=0`; браузерный прогон до PASS ~227,2 с, полный цикл QEMU ~4 мин 09 с, выключение ~7,5 с; `qemu-img check` — 0 ошибок (0,58 % allocated) |
| `SHUTDOWN_FIREFOX` | **PASS** | QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; один `sudo -n systemctl poweroff`, выключение ~8,0 с |
| `SHUTDOWN_CHROMIUM` | **PASS** | QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; выключение ~7,5 с |
| `FINAL_DIGESTS` | **PASS** | после обоих выключений: исходный qcow2 OK, `browser-base.qcow2` OK, `browser-base.json` OK, `candidate.tar` OK, `device-baseline.tar` OK, `dialog-baseline.tar` OK, `keyboard-baseline.tar` OK, `list-baseline.tar` OK, Linux-архив OK (в каталоге сборки и в гостях); `sources.sha256`/`archive.sha256` сверены до и после; кеш не изменился |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет.

## Полезная нагрузка архива и проверка в гостях

- **Изменение поставки:** относительно предыдущего Linux-архива `ec829c6a` в полезной
  нагрузке изменены ровно `src/xgw/ui/app.js` и `src/xgw/ui/index.html`; размер архива —
  **2 209 494 байт** (предыдущий — 2 209 381 байт). SHA-256 `app.js`
  `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` и `index.html`
  `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` совпали с
  принятым исходником `7a21bb89` и с файлами, извлечёнными из архива; остальные
  поставляемые файлы (`README.md`, `pyproject.toml`, `config.example.toml`, `src`,
  `packaging`, `vpn_ui`, `third_party`) не изменились.
- **Помощник проверки:** `release_archive_web` получил `--device-focus-baseline`
  (передаёт `--device-focus-baseline` браузерному сценарию и увеличивает лимит браузерного
  запуска до 360 с); `TARGET` 9/9 и `REGRESSION` 9/9 подтверждают это и прежние
  контракты.
- **Временная установка:** помощник сверил SHA-256 Linux-архива (`ARCHIVE=PASS`),
  распаковал и установил его во временный префикс (`MANIFEST=MATCH FILES=636`,
  `IMPORTS=INSTALLED_PREFIX`), проверил 10 ресурсов панели на диске
  (`INSTALLED_ASSETS=PASS FILES=10`) и 8 ресурсов по HTTP
  (`SERVED_ASSETS=PASS FILES=8`); панель запускалась из временного установленного
  префикса.
- **Фокус устройств и записей:** на прежней панели `e68c5aec` воспроизведены оба сброса
  фокуса (`DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST`); на
  поставленном кандидате подтверждены все семь шагов: сохранение фокуса на сервере
  переименованного устройства и на ссылке скачивания обновлённой записи; переход фокуса к
  заголовку «Устройства» при исчезновении записей, выключении direct-контрола и удалении
  устройства; сохранение внешнего фокуса в поле добавления; переход к соседнему заголовку
  «Трафик» при скрытии всей карточки; запросов записи/POST и JS-ошибок нет
  (`NO_WRITES`). Прежние сценарии вкладок, подсказок, списка FreePool, подписок, диалогов
  подписок и ссылок и фокуса списков также прошли в обоих браузерах с воспроизведением
  отказов на прежних панелях и без POST.
- **Изоляция и сохранность:** гости запущены с `-nic none` (только `lo`), входы — на
  отдельном ext4-диске с `readonly=on` и смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`);
  браузеры и Playwright взяты из принятого кеша, установка браузеров не выполнялась;
  `boot_id` Firefox и Chromium различаются. Рабочий шлюз не менялся: контрольные суммы его
  конфигурационных файлов и состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`,
  прежние `MainPID`, `NRestarts=0`) совпали до и после; временные диски, seed,
  trial-образы, распакованные исходники и кандидат удалены; кеш и локальная сборка
  сохранены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `210c3f9b` не меняет принятый код `7a21bb89` и добавляет в `release_archive_web`
передачу контроля диалогового/устройственного фокуса; `TARGET` 9/9 и `REGRESSION` 9/9
пройдены. Две независимые сборки дали побайтно одинаковый Linux-архив (2 209 494 байт,
SHA-256 `2119d502…`); относительно `ec829c6a` изменены только `src/xgw/ui/app.js` и
`src/xgw/ui/index.html`, оба равны принятому исходнику. Firefox `162.0` и Chromium
`160.0.8195.19` на временной установке архива подтвердили `ARCHIVE=PASS`,
`MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`,
`SERVED_ASSETS=PASS FILES=8`, все прежние проверки, воспроизведение отказов фокуса
устройств/записей на прежней панели и полный кандидатский сценарий без POST/ошибок.
Гости выключены штатно, кеш и входы не изменились, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
