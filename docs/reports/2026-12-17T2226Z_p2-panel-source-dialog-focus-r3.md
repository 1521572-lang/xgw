# ThinkCentre · P2 · Повторная проверка фокуса после закрытия диалогов (R3)

Повторный прогон после исправления `45e83582`: `restoreListFocus` теперь разрешает
возврат фокуса, когда активный элемент принадлежит именно закрытому диалогу
(`closedDialog?.contains(active)`), а `restoreSourceDialogFocus` передаёт этот диалог в
`setTimeout(…, 0)`. На хосте `NODE_BASELINE` воспроизводит оба прежних отказа (2 fail из
5: фокус ещё в закрытом редакторе и фокус ещё в закрытом подтверждении), кандидат проходит
`NODE` 59/59 и `REGRESSION` 341/341. Браузерный блок полностью прошёл в обоих браузерах:
Firefox `162.0` — включая отмену удаления исчезнувшей подписки и сохранение фокуса в поле
добавления после следующего опроса; Chromium `160.0.8195.19` — оба диалоговых сценария и
проверку фокуса после следующего опроса. Все прежние проверки вкладок/подсказок/FreePool и
фокуса двух списков также пройдены. `PIN`, `NODE_BASELINE`, `NODE`, `REGRESSION`, `CACHE`,
`FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` —
**PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-source-dialog-focus-r3-2026-12-17-45e83582` |
| SHA ТЗ (коммит публикации карточки) | `b153e7e0d4d6005c10024a545a71e865e1e3bb9f` |
| Предыдущий отчёт очереди (21:48 UTC) | `a507047186d0374e66fa962c724c4f1237049fbc` — `2026-12-17T2148Z_p2-panel-source-dialog-focus-r2.md`, входит в ТЗ |
| Кандидат | `45e835821df3c0a24a3b0539a5b5785aa8299bff` |
| Родитель и предок бандла | `175867d125d691ca5f9fc0794d277e363b07cb38` — совпал (`candidate^`); `git diff --exit-code b89852d7 → 175867d1` по `src/xgw/ui/app.js`, `tests/test_panel_reads_web.cjs`, `tests/panel_server_tabs_browser.py` — отличий нет |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-focus-r3-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `429c819b18f3e60eda2bc5402f219a9847255a3e9700fc12490cc410f42c7aa1` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e22a3fc46ac2a386da1e934ee520809f828336d64e893d1d2745d2ac1d433eda` — сверен на хосте и в гостях; изменены 3 файла: `src/xgw/ui/app.js`, `tests/panel_server_tabs_browser.py`, `tests/test_panel_reads_web.cjs` (`5dbaf1e0b3d67ffe12ad169f01b11b94e3fb914475964d9e25083abba4a5beba`) |
| SHA-256 parent-app.tar | `db04a748f25a73fe168a4eaa0495bfd63e70f786f2818308dbc177d4fc35695a` — только `src/xgw/ui/app.js`; использован для `NODE_BASELINE` |
| Контроль диалогов | ревизия `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2`; SHA-256 `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915`; сверен |
| Контроль вкладок / списков | `3813c835…` / `096cc5a1…`; SHA-256 `keyboard-baseline.tar` `0545e77f…` / `list-baseline.tar` `bdce1ff4…`; сверены |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.qcow2 / browser-base.json | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` / `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` — сверены до запуска и после обоих выключений |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, Node.js `v24.22.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `boot_id`: Firefox `154cd2dc-28c3-4404-b62d-6ed5f5697de4`, Chromium `125b7a45-92f4-4780-931b-47d86d56436c` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `failed`, `dialog_baseline`, `keyboard_baseline`, `list_baseline` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 3 файла; `candidate.tar`, `parent-app.tar`, три baseline-tar и `sources.sha256` совпали; JS и оба теста родителя побайтно равны предыдущему кандидату `b89852d7` |
| `NODE_BASELINE` | **PASS (отказы воспроизведены)** | родительский `app.js` + новый `test_panel_reads_web.cjs`: 5 тестов `subscription dialog focus:`, 3 pass, **2 fail**: `while the closed editor still has focus` (`0 !== 1`) и `missing trigger while the closed confirmation still has focus` (`0 !== 1`); `NODE_BASELINE RC=1` (354,16 мс); сценарии `after native focus clears`, `when another control has focus`, `when the editor reopens` прошли |
| `NODE` | **PASS** | 59 tests, **59 pass**, 0 fail, 0 skipped за 1,40 с (`tests/test_panel_reads_web.cjs` + `tests/test_zapret2_web_refresh.cjs`, хост); `NODE RC=0` |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 skipped за 128,57 с (`tests/test_panel.py` 261 + `tests/test_zapret2_panel.py` 80, хост); `REGRESSION RC=0` |
| `CACHE` | **PASS** | `images.sha256` (принятый qcow2, `browser-base.qcow2`, `browser-base.json`) сверены до запуска; созданы отдельные `trial.qcow2` для Firefox (50 с) и Chromium (46 с) с backing на кеш; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` в обоих гостях; входы смонтированы `ro,relatime` |
| `FIREFOX` | **PASS** | Firefox `162.0`, `boot_id` `154cd2dc-28c3-4404-b62d-6ed5f5697de4`; все метки: `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`, `POOL_FOCUS_BASELINE=REPRODUCED`, `POOL_FOCUS=PASS`, `SUBS_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS=PASS`, `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`, **`SOURCE_EDIT_FOCUS=PASS DRAFT=PASS REMOVED_SOURCE_FALLBACK=PASS NO_WRITES=PASS`**, `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`, **`SOURCE_LINK_FOCUS=PASS SAME_LINK=PASS POLL=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`**; `BROWSER_firefox RC=0`; от запуска QEMU до завершения браузерного прогона ~224,3 с (3 мин 44 с), полный цикл ~4 мин 07 с, выключение ~11,4 с; QEMU RC=0 |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `boot_id` `125b7a45-92f4-4780-931b-47d86d56436c`; все те же метки, включая `SOURCE_EDIT_FOCUS=PASS DRAFT=PASS REMOVED_SOURCE_FALLBACK=PASS NO_WRITES=PASS` и `SOURCE_LINK_FOCUS=PASS SAME_LINK=PASS POLL=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`; `BROWSER_chromium RC=0`; от запуска QEMU до завершения браузерного прогона ~153,2 с (2 мин 33 с), полный цикл ~2 мин 51 с, выключение ~7,1 с; QEMU RC=0 |
| `SHUTDOWN_FIREFOX` | **PASS** | `qemu-img check` trial — 0 ошибок (0,70 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `SHUTDOWN_CHROMIUM` | **PASS** | `qemu-img check` trial — 0 ошибок (0,40 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `FINAL_DIGESTS` | **PASS** | после обоих выключений: исходный qcow2 OK, `browser-base.qcow2` OK, `browser-base.json` OK, `candidate.tar` OK, `dialog-baseline.tar` OK, `keyboard-baseline.tar` OK, `list-baseline.tar` OK; `sources.sha256` в гостях сверены до и после; кеш не изменился |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Что изменено и что подтверждено

Кандидат `45e83582` меняет `src/xgw/ui/app.js`, `tests/panel_server_tabs_browser.py` и
`tests/test_panel_reads_web.cjs`:

- **`restoreListFocus(list, previous, fallback, closedDialog)`:** кроме `previous` и
  `document.body` допускается активный элемент внутри `closedDialog`
  (`closedDialog?.contains(active)`); иначе поведение прежнее (фокус на элемент с тем же
  `data-list-action`, при отсутствии — на `fallback`; если активен другой контрол, фокус не
  забирается);
- **`restoreSourceDialogFocus(dialog, origin)`:** в `setTimeout(…, 0)` при `!dialog.open`
  вызывает `restoreListFocus(origin.list, origin.button, $("add-text"), dialog)` — это
  одновременно закрывает случай Chromium (фокус ещё в закрытом редакторе/подтверждении до
  сброса) и случай Firefox (фокус удерживается на кнопке закрытого диалога дольше 0 мс);
- **Node-контракты:** 4 параметризованных сценария `subscription dialog focus:`
  (`after native focus clears`, `while the closed editor still has focus`, `when another
  control has focus`, `when the editor reopens`) и отдельный тест `missing trigger while
  the closed confirmation still has focus`; на родителе падают ровно два ожидаемых
  (закрытый редактор и закрытое подтверждение), на кандидате все 5 проходят;
- **браузерные проверки:** после Escape и возврата фокуса на кнопку редактирования
  выполняется следующий опрос состояния (изменение `host`) — кнопка редактирования остаётся
  в фокусе; после исчезновения подписки и отмены удаления фокус переходит в `#add-text` и
  сохраняется там после повторного появления строки в следующем опросе. В сценарии ссылок
  подтверждены возврат к той же ссылке после перестановки строк, сохранение фокуса при
  следующем опросе и сохранение фокуса в `#add-text` при удалении строки из очередного
  снимка.

Подтверждённые результаты в каждом браузере:

- `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED` и `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED` — на
  прежней панели `9607f12a` фокус после диалогов теряется;
- `SOURCE_EDIT_FOCUS=PASS DRAFT=PASS REMOVED_SOURCE_FALLBACK=PASS NO_WRITES=PASS`:
  черновик и фокус в редакторе переживают обновление; Escape возвращает фокус к новой
  кнопке редактирования; после следующего опроса кнопка остаётся в фокусе; при
  исчезновении подписки отмена удаления переводит фокус в поле добавления, где он остаётся
  после повторного появления строки;
- `SOURCE_LINK_FOCUS=PASS SAME_LINK=PASS POLL=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`:
  после перестановки строк отмена возвращает фокус к той же ссылке, следующий опрос его
  сохраняет, внешний фокус в поле добавления не забирается при удалении строки;
- прежние `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`,
  `POOL_FOCUS_BASELINE`/`POOL_FOCUS`, `SUBS_FOCUS_BASELINE`/`SUBS_FOCUS` — PASS;
- в новых сценариях запросов записи/POST и JS-ошибок нет (`NO_WRITES`; `READS`/`WRITES`/
  `ERRORS` пусты в соответствующих контекстах). Сбоев и незавершённых проверок фокуса нет.

## Подготовка, изоляция и сохранность

Принятый кеш `browser-base.qcow2` (`41128ebe…`) и запись `browser-base.json`
(`f3e284ff…`) использованы без изменений; для каждого браузера создан отдельный
`trial.qcow2` (50 с и 46 с). Входы (`candidate.tar`, `dialog-baseline.tar`,
`keyboard-baseline.tar`, `list-baseline.tar`, `sources.sha256`) переданы отдельным
ext4-диском с `readonly=on` и смонтированы в гостях с `ro` (`INPUTS_OPTIONS=ro,relatime`).
Оба гостя запущены с `-nic none` (только `lo`), браузеры взяты из кеша, установка
Playwright/браузеров не выполнялась. После обоих выключений все SHA-256 (исходный qcow2,
кеш, tar-файлы) совпали; кеш оставлен локально для следующих прогонов.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после; временные диски, seed, trial-образы, распакованные исходники и кандидат удалены;
кеш сохранён. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `45e83582` разрешает возврат фокуса, когда активный элемент всё ещё принадлежит
закрытому диалогу; это устраняет оба прежних блокера: закрытый редактор в Chromium и
закрытое подтверждение в Firefox. `NODE_BASELINE` воспроизводит оба отказа родителя
(2 fail из 5), `NODE` 59/59 и `REGRESSION` 341/341 пройдены. Firefox `162.0` и Chromium
`160.0.8195.19` прошли весь браузерный блок: прежние вкладки/подсказки/FreePool, фокус
списков, контроль потери фокуса на прежней панели, оба диалоговых сценария с сохранением
черновика, возвратом фокуса и его сохранением при следующем опросе, без запросов записи.
Оба гостя выключены штатно; кеш и входы не изменились; рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
