# ThinkCentre · P2 · Фокус в списках устройств и записей веб-панели

Кандидат `7a21bb89` сохраняет клавиатурный фокус в карточке «Устройства» и списке записей
при обновлении состояния: фокус остаётся на том же действии для того же устройства или
файла, при исчезновении/выключении действия переходит к заголовку «Устройства», при
скрытии всей карточки — к соседнему заголовку «Трафик», а фокус снаружи карточки не
забирается. В обоих браузерах воспроизведён отказ на прежней панели, затем пройден
кандидатский сценарий и все прежние проверки. На хосте `NODE` 59/59 и `REGRESSION`
341/341. Firefox `162.0` и Chromium `160.0.8195.19` прошли полный браузерный блок:
**`DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST`** и
**`DEVICE_FOCUS=PASS SAME_DEVICE=PASS SAME_RECORD=PASS RECORD_REMOVED=PASS
CONTROL_DISABLED=PASS DEVICE_REMOVED=PASS OUTSIDE_FOCUS=PASS LAN_REMOVED=PASS
NO_WRITES=PASS`**; прежние сценарии вкладок, подсказок, FreePool, подписок, диалогов и
фокуса списков также прошли. `PIN`, `NODE`, `REGRESSION`, `CACHE`, `FIREFOX`,
`CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` — **PASS**; на
рабочем шлюзе только чтения — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-device-refresh-focus-2026-12-18-7a21bb89` |
| SHA ТЗ (коммит публикации карточки) | `3f01303a88790deb19373f343a3ec5b73c900044` |
| Предыдущий отчёт очереди (01:47 UTC) | `75a1b8714839be473c28b145c545d60a9ba92081` — `2026-12-18T0147Z_p1-xray-window-pair-pin-r2.md`, входит в ТЗ |
| Кандидат | `7a21bb893faba3b1a7cbb7588fb9a99f38b3b2cb` |
| Родитель и предок бандла | `e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-device-refresh-focus-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `f991da4dd2682d929daeb7a7733431eec1352bf3ac7cc094aa1501cde3ae9658` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `cd385c0bc4dcfaebc75c96b5cb4f217c230af0feb8c2e35a75d660479a20a3e1` — изменены 3 файла: `src/xgw/ui/app.js`, `src/xgw/ui/index.html`, `tests/panel_server_tabs_browser.py` (`5d4045b024d00ed026a6ff5e3cdc68d12297095fd172bc2e905f49e5c4424aa4`); сверен на хосте и в гостях |
| Контроль устройств/записей | родитель `e68c5aec…`; SHA-256 `device-baseline.tar` `c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753`; сверен |
| Контроль вкладок / списков / диалогов | `3813c835…` / `096cc5a1…` / `9607f12a…`; SHA-256 `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf`, `list-baseline.tar` `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1`, `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915`; сверены |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.qcow2 / browser-base.json | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` / `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` — сверены до запуска и после обоих выключений |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, Node.js `v24.22.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `boot_id`: Firefox `9bd1591d-8085-4086-8c18-2e4e8f9fb697`, Chromium `14597279-683c-44d0-95d3-db515c50647a` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `keyboard`, `lists`, `dialogs` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 3 ожидаемых файла `src/xgw/ui/app.js`, `src/xgw/ui/index.html`, `tests/panel_server_tabs_browser.py`; сверены `candidate.tar`, `device-baseline.tar`, `keyboard-baseline.tar`, `list-baseline.tar`, `dialog-baseline.tar`, `sources.sha256`; прежние контроли байт-в-байт те же, что в принятых прогонах |
| `NODE` | **PASS** | 59 tests, **59 pass**, 0 fail, 0 skipped за 2679,73 мс (`tests/test_panel_reads_web.cjs`, `tests/test_zapret2_web_refresh.cjs`, хост); `NODE RC=0` |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 skipped за 133,13 с (`tests/test_panel.py` 261 + `tests/test_zapret2_panel.py` 80, хост); `REGRESSION RC=0` |
| `CACHE` | **PASS** | `images.sha256` (принятый qcow2, `browser-base.qcow2`, `browser-base.json`) сверены до запуска; созданы отдельные `trial.qcow2` для Firefox (53 с) и Chromium (54 с) с backing на кеш; в обоих гостях `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`, входы смонтированы `ro,relatime`, сеть только `lo` (`-nic none`) |
| `FIREFOX` | **PASS** | Firefox `162.0`, `boot_id` `9bd1591d-8085-4086-8c18-2e4e8f9fb697`; все метки: `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`, `POOL_FOCUS_BASELINE=REPRODUCED`, `POOL_FOCUS=PASS`, `SUBS_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS=PASS`, `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`, `SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`, `SOURCE_LINK_FOCUS=PASS`; новые: **`DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST`** и **`DEVICE_FOCUS=PASS SAME_DEVICE=PASS SAME_RECORD=PASS RECORD_REMOVED=PASS CONTROL_DISABLED=PASS DEVICE_REMOVED=PASS OUTSIDE_FOCUS=PASS LAN_REMOVED=PASS NO_WRITES=PASS`**; `BROWSER_firefox RC=0`; браузерный прогон до PASS ~257,3 с, полный цикл QEMU ~7 мин 57 с (штатное выключение заняло ~209,5 с из-за остановки `unattended-upgrades.service`; QEMU дождались, код 0); `qemu-img check` — 0 ошибок (0,76 % allocated) |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `boot_id` `14597279-683c-44d0-95d3-db515c50647a`; все те же метки, включая `DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST` и `DEVICE_FOCUS=PASS SAME_DEVICE=PASS SAME_RECORD=PASS RECORD_REMOVED=PASS CONTROL_DISABLED=PASS DEVICE_REMOVED=PASS OUTSIDE_FOCUS=PASS LAN_REMOVED=PASS NO_WRITES=PASS`; `BROWSER_chromium RC=0`; браузерный прогон до PASS ~183,5 с, полный цикл QEMU ~3 мин 30 с, выключение ~8,6 с; `qemu-img check` — 0 ошибок (0,42 % allocated) |
| `SHUTDOWN_FIREFOX` | **PASS** | QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; один `sudo -n systemctl poweroff`; QEMU завершился штатно (выключение ~209,5 с: гостю потребовалось время на остановку `unattended-upgrades.service`, после чего `reboot: Power down`; ожидание QEMU было расширено до 700 с) |
| `SHUTDOWN_CHROMIUM` | **PASS** | QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; выключение ~8,6 с |
| `FINAL_DIGESTS` | **PASS** | после обоих выключений: исходный qcow2 OK, `browser-base.qcow2` OK, `browser-base.json` OK, `candidate.tar` OK, `device-baseline.tar` OK, `keyboard-baseline.tar` OK, `list-baseline.tar` OK, `dialog-baseline.tar` OK; `sources.sha256` в гостях сверены до и после; кеш не изменился |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет.

## Сценарий `DEVICE_FOCUS`: что подтверждено

Новый сценарий `check_device_focus_refresh` (отдельные контексты для прежней панели
`device-baseline` и для кандидата) в демо-панели на loopback:

1. **Сохранение фокуса при переименовании устройства.** Фокус на комбобоксе «Сервер для
   устройства Устройство стенда»; после изменения имени (`Новое имя`) и обновления
   состояния комбобокс «Сервер для устройства Новое имя» остаётся в фокусе. На прежней
   панели фокус теряется (`DEVICE_CONTROL=LOST`).
2. **Сохранение фокуса при обновлении записи.** Фокус на ссылке «Скачать запись»; после
   переименования записи (`Обновлённая запись`) фокус остаётся на ссылке скачивания
   обновлённой записи. На прежней панели фокус теряется (`RECORD_LINK=LOST`).
3. **Исчезновение записей.** После очистки списка файлов фокус переходит к заголовку
   «Устройства» (`#devices-title`).
4. **Выключение действия.** После появления причины недоступности direct-контрола
   (`Российские адреса устройства Новое имя`) он становится disabled, фокус переходит к
   заголовку «Устройства».
5. **Исчезновение устройства.** После удаления устройства из состояния его комбобокс
   исчезает (`count=0`), фокус переходит к заголовку «Устройства».
6. **Сохранение внешнего фокуса.** Фокус в поле добавления `#add-text`; после
   переименования оставшегося устройства фокус остаётся на `#add-text` (не забирается
   обновлением строк).
7. **Скрытие всей карточки.** После очистки `lan` карточка скрывается, фокус переходит к
   соседнему заголовку «Трафик» (`#usage-title`).

На прежней панели `e68c5aec` воспроизведены оба сброса фокуса: печатается
`DEVICE_FOCUS_BASELINE=REPRODUCED DEVICE_CONTROL=LOST RECORD_LINK=LOST`; в контрольном
контексте записей/POST и JS-ошибок нет. На кандидате все семь шагов проходят; во всех
контекстах `reads`/`writes`/`errors` пусты (`NO_WRITES`). Одновременно в обоих браузерах
подтверждены все прежние проверки: вкладки (`CANDIDATE`, `TOOLTIPS`), список FreePool
(`POOL_STATUS`, `POOL_FOCUS`), подписки (`SUBS_FOCUS`), диалоги подписок и ссылок
(`SOURCE_EDIT_FOCUS`, `SOURCE_LINK_FOCUS`) с воспроизведением отказов на прежних
панелях и отсутствием записей/POST.

## Изоляция, сохранность и рабочий шлюз

Оба гостя запущены из отдельных дочерних `trial.qcow2` (53 с и 54 с) с `-nic none`
(только `lo`), входы — на отдельном ext4-диске с `readonly=on` и смонтированы `ro`
(`INPUTS_OPTIONS=ro,relatime`); браузеры и Playwright взяты из принятого кеша, установка
браузеров не выполнялась. `boot_id` Firefox и Chromium различаются. Первый Firefox-гость
при штатном выключении задержался на остановке `unattended-upgrades.service` (~209,5 с);
QEMU дождались до чистого `reboot: Power down` (код 0), помощник выключения — PASS;
Chromium выключился за ~8,6 с. После обоих выключений все SHA-256 (исходный qcow2, кеш,
пять tar-архивов) совпали; кеш оставлен локально для следующих прогонов.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после; временные диски, seed, trial-образы, распакованные исходники и кандидат удалены;
кеш сохранён. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `7a21bb89` сохраняет фокус в карточке устройств и списке записей при обновлении
состояния, переводит его на заголовок «Устройства» или «Трафик» при исчезновении
действия/карточки и не забирает внешний фокус; на прежней панели оба сброса фокуса
воспроизводятся. `NODE` 59/59, `REGRESSION` 341/341; Firefox `162.0` и Chromium
`160.0.8195.19` прошли все прежние сценарии и новые проверки `DEVICE_FOCUS` без
запросов записи/POST и JS-ошибок. Гости выключены штатно, кеш и входы не изменились,
рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
