# ThinkCentre · P2 · Повторная проверка фокуса после закрытия диалогов

Повторный прогон после исправления `b89852d7`: возврат фокуса в диалогах перенесён в
`setTimeout(…, 0)` с проверкой `!dialog.open`. На хосте `NODE_BASELINE` воспроизводит
отказ родителя (1 из 3 сценариев), кандидат проходит `NODE` 57/57 и `REGRESSION` 341/341.
Chromium `160.0.8195.19` прошёл весь браузерный блок, включая оба новых диалоговых
сценария (`SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS=PASS`). Firefox `162.0` прошёл
прежние проверки, фокус списков, контроль диалогов и возврат фокуса после Escape в
редакторе, но **не прошёл** шаг возврата фокуса в поле добавления после отмены удаления
исчезнувшей подписки: `#add-text` не получил фокус. Первая незавершённая фаза — `FIREFOX`,
`tests/panel_server_tabs_browser.py:320`, `check_subscription_dialog_focus`; причина
диагностирована (в Firefox в обработчике `close` и в `setTimeout(0)` активной ещё остаётся
кнопка «Отмена» внутри закрытого `confirm-dialog`, поэтому `restoreListFocus` выходит без
восстановления, а фокус переходит на `BODY` лишь примерно через 20 мс). `PIN`,
`NODE_BASELINE`, `NODE`, `REGRESSION`, `CACHE`, `CHROMIUM`, `SHUTDOWN_FIREFOX`,
`SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` — **PASS**; `FIREFOX` — **FAIL**; рабочий шлюз не
менялся — **`APPLY=SKIPPED`**. Итог — **`FAIL`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-source-dialog-focus-r2-2026-12-17-b89852d7` |
| SHA ТЗ (коммит публикации карточки) | `f3df8d04c0eb65a1c12038ce1d94d99a55fcb27e` |
| Предыдущий отчёт очереди (21:09 UTC) | `f884300743508ca8d7a0797f8e7885040fffb0c5` — `2026-12-17T2109Z_p2-panel-source-dialog-focus.md`, входит в ТЗ |
| Кандидат | `b89852d7f7b3519d35a051744872c12e5eae6615` |
| Родитель и предок бандла | `228248124b3bf1b359681d65b9f93760f148df33` — совпал (`candidate^`); `git diff --exit-code 2766f2e9 → 22824812` по `src/xgw/ui/app.js` и `tests/test_panel_reads_web.cjs` — отличий нет |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-focus-r2-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `caad923bec39b476a2b1dd5d6e47102a19d91e5766d196b400dfeb84e813dd90` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `7b9042d05666f9e5aef5b092928250bcebcbf4b35ae2efd95e4134fe246ea0bb` — сверен на хосте и в гостях; изменены 2 файла: `src/xgw/ui/app.js`, `tests/test_panel_reads_web.cjs` (`dad5e7e4b231e0adb39e21adf89021dd908a6216307db47e04f42b479a4f7eab`) |
| SHA-256 parent-app.tar | `34f68e320c03350c818b6955b952d2382110260026f21870758cfea9dd463b0c` — только `src/xgw/ui/app.js`; использован для `NODE_BASELINE` |
| Контроль диалогов | ревизия `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2`; SHA-256 `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915`; сверен |
| Контроль вкладок / списков | `3813c835…` / `096cc5a1…`; SHA-256 `keyboard-baseline.tar` `0545e77f…` / `list-baseline.tar` `bdce1ff4…`; сверены |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.qcow2 / browser-base.json | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` / `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` — сверены до запуска и после обоих выключений |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, Node.js `v24.22.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `boot_id`: Firefox `d64eef47-afcb-4aed-98f0-f04bcb381bb2`, Chromium `457855ec-0256-4af1-a93c-c6fd583e0263` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `failed`, `dialog_baseline`, `keyboard_baseline`, `list_baseline` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; `candidate.tar`, `parent-app.tar`, три baseline-tar и `sources.sha256` совпали; JS/тест родителя побайтно равны предыдущему кандидату `2766f2e9` |
| `NODE_BASELINE` | **PASS (отказ воспроизведён)** | родительский `app.js` + новый `test_panel_reads_web.cjs`: выбрано 3 теста `subscription dialog focus:`, 2 pass, **1 fail** — `subscription dialog focus: after native focus clears` (`0 !== 1`), `NODE_BASELINE RC=1` (306,95 мс); два сценария защиты фокуса прошли |
| `NODE` | **PASS** | 57 tests, **57 pass**, 0 fail, 0 skipped за 1,34 с (`tests/test_panel_reads_web.cjs` + `tests/test_zapret2_web_refresh.cjs`, хост); `NODE RC=0` |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 skipped за 121,71 с (`tests/test_panel.py` 261 + `tests/test_zapret2_panel.py` 80, хост); `REGRESSION RC=0` |
| `CACHE` | **PASS** | `images.sha256` (принятый qcow2, `browser-base.qcow2`, `browser-base.json`) сверены до запуска; созданы отдельные `trial.qcow2` для Firefox (45 с) и Chromium (42 с) с backing на кеш; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` в обоих гостях; входы смонтированы `ro,relatime` |
| `FIREFOX` | **FAIL** | Firefox `162.0`, `boot_id` `d64eef47-afcb-4aed-98f0-f04bcb381bb2`; прошли `BASELINE`, `CANDIDATE`, `TOOLTIPS`, `POOL_STATUS`, `POOL_FOCUS_BASELINE`/`POOL_FOCUS`, `SUBS_FOCUS_BASELINE`/`SUBS_FOCUS`, `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`, возврат фокуса на кнопку редактирования после Escape (строка 310) и сохранение черновика; **остановка** на `tests/panel_server_tabs_browser.py:320` (`expect(page.locator("#add-text")).to_be_focused()`) после отмены удаления исчезнувшей подписки: фактический активный элемент — `BODY`; `BROWSER_firefox RC=1`; не достигнуты `SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS_BASELINE`, `SOURCE_LINK_FOCUS=PASS` |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `boot_id` `457855ec-0256-4af1-a93c-c6fd583e0263`; все метки: прежние проверки, фокус списков, `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`, **`SOURCE_EDIT_FOCUS=PASS DRAFT=PASS REMOVED_SOURCE_FALLBACK=PASS NO_WRITES=PASS`**, `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`, **`SOURCE_LINK_FOCUS=PASS SAME_LINK=PASS POLL=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`**; `BROWSER_chromium RC=0`; от запуска QEMU до завершения браузерного прогона ~138,0 с (2 мин 18 с), полный цикл ~2 мин 32 с, выключение ~5,8 с; QEMU RC=0 |
| `SHUTDOWN_FIREFOX` | **PASS** | `qemu-img check` trial — 0 ошибок (0,71 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0; гость выключился штатно после провала браузерной проверки |
| `SHUTDOWN_CHROMIUM` | **PASS** | `qemu-img check` trial — 0 ошибок (0,40 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `FINAL_DIGESTS` | **PASS** | после обоих выключений: исходный qcow2 OK, `browser-base.qcow2` OK, `browser-base.json` OK, `candidate.tar` OK, `dialog-baseline.tar` OK, `keyboard-baseline.tar` OK, `list-baseline.tar` OK; `sources.sha256` в гостях сверены до и после; кеш не изменился |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Первая незавершённая фаза — **`FIREFOX`**; точная причина и фактический активный элемент
приведены ниже.

## Первый блокер FIREFOX: фокус в поле добавления после отмены удаления подписки

Официальный прогон `firefox` (overlay из кеша, `-nic none`, входы `ro`): после успешных
прежних проверок, фокуса списков, контрольного `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED` и
проверки возврата фокуса на кнопку «Изменить подписку Проверочная» после Escape (строка
310 пройдена) тест выполнил:

1. Нажатие «Убрать подписку Проверочная» → открыт `#confirm-dialog`;
2. в состоянии подписка удалена (`state["subscriptions"] = []`), строка исчезла;
3. нажата «Отмена» в `#confirm-dialog`, диалог скрыт;
4. ожидание `#add-text` в фокусе (`tests/panel_server_tabs_browser.py:320`) не выполнено за
   5 с: `AssertionError`, фактический активный элемент — `BODY`. `BROWSER_firefox RC=1`.

Диагностический прогон Firefox `162.0` из того же кеша (свежий дочерний образ, `-nic none`,
входы `ro`) с фиксацией `document.activeElement` по шагам:

- **после Escape в редакторе:** активна кнопка `BUTTON.icon-btn` с
  `aria-label="Изменить подписку Проверочная"` и `data-list-action='["edit","Проверочная"]'`
  — возврат фокуса после Escape работает;
- **перед отменой подтверждения:** активна кнопка `BUTTON.btn.ghost` (кнопка «Отмена»)
  внутри открытого `#confirm-dialog`;
- **в обработчике `close` после обработчика приложения:** активной остаётся та же
  `BUTTON.btn.ghost` («Отмена») при `dialogOpen=false`;
- **через 0 мс после `close`:** всё ещё `BUTTON.btn.ghost`; **через 20, 100 и 300 мс:**
  `BODY`;
- **после отмены:** активен `BODY`; `ADD_FOCUSED=False`; запросов записи и ошибок нет
  (`READS=[] WRITES=[] ERRORS=[]`).

Причина — тот же класс гонки, что и в первом прогоне, но на другом браузере. Кандидат
`b89852d7` переносит восстановление фокуса в `setTimeout(…, 0)` и проверяет
`if (!dialog.open) restoreListFocus(origin.list, origin.button, $("add-text"))`. В Chromium
к моменту срабатывания таймера активным уже становится `BODY`, поэтому восстановление
проходит и весь Chromium-блок зелёный. В Firefox в обработчике `close` и в момент
`setTimeout(0)` активной ещё остаётся кнопка «Отмена» внутри закрытого
`#confirm-dialog`; условие `restoreListFocus` (`active !== previous && active !==
document.body`) возвращает управление без восстановления, а примерно через 20 мс Firefox
переводит фокус на `BODY` — таймер уже отработал, и `#add-text` не получает фокус. На шаге
редактирования (Escape) таймер успевает после сброса фокуса, поэтому строка 310 проходит;
на шаге подтверждения удаления — нет. В первом прогоне R1 этот шаг в Firefox проходил
(синхронное восстановление), а теперь стал регрессией R2. Первая незавершённая проверка —
`FIREFOX`, `check_subscription_dialog_focus`; `SOURCE_EDIT_FOCUS=PASS`,
`SOURCE_LINK_FOCUS_BASELINE` и `SOURCE_LINK_FOCUS=PASS` в Firefox не достигнуты.

## Остальные проверки в браузерах

- **Chromium:** все прежние сценарии и оба новых диалоговых сценария пройдены: сохранение
  черновика, возврат фокуса к кнопке редактирования после Escape, переход в `#add-text`
  после отмены удаления исчезнувшей подписки; возврат к той же ссылке после перестановки
  строк, сохранение фокуса при следующем опросе и сохранение внешнего фокуса в
  `#add-text`; записей/POST и JS-ошибок в новых сценариях нет.
- **Firefox:** прежние проверки, фокус списков и контроль потери фокуса на прежней панели
  пройдены; шаг Escape в редакторе также пройден, но сценарий диалога подписки остановлен
  на возврате фокуса в поле добавления после отмены подтверждения удаления.

## Подготовка, изоляция и сохранность

Принятый кеш `browser-base.qcow2` (`41128ebe…`) и запись `browser-base.json`
(`f3e284ff…`) использованы без изменений; для каждого браузера создан отдельный
`trial.qcow2` (45 с и 42 с). Входы (`candidate.tar`, `dialog-baseline.tar`,
`keyboard-baseline.tar`, `list-baseline.tar`, `sources.sha256`) переданы отдельным
ext4-диском с `readonly=on` и смонтированы в гостях с `ro` (`INPUTS_OPTIONS=ro,relatime`).
Оба гостя запущены с `-nic none` (только `lo`), браузеры взяты из кеша, установка
Playwright/браузеров не выполнялась. После обоих выключений все SHA-256 (исходный qcow2,
кеш, tar-файлы) совпали; кеш оставлен локально для следующих прогонов.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после; временные диски, seed, trial-образы, диагностический образ, распакованные исходники
и кандидат удалены; кеш сохранён. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `b89852d7` переносит возврат фокуса в `setTimeout(…, 0)` с проверкой
`!dialog.open`; `NODE_BASELINE` воспроизводит отказ родителя (1 из 3), `NODE` 57/57 и
`REGRESSION` 341/341 пройдены. Chromium `160.0.8195.19` полностью прошёл браузерный блок,
включая оба новых диалоговых сценария. Firefox `162.0`, однако, **не прошёл** шаг возврата
фокуса в поле добавления после отмены удаления исчезнувшей подписки: в момент `close` и
`setTimeout(0)` активной остаётся кнопка «Отмена» внутри закрытого `#confirm-dialog`,
поэтому `restoreListFocus` выходит без восстановления, а фокус переходит на `BODY` лишь
примерно через 20 мс; `#add-text` в фокусе не оказывается. Первая незавершённая фаза —
`FIREFOX` (`tests/panel_server_tabs_browser.py:320`). Остальные фазы, выключение обоих
гостей и сохранность кеша/входов — PASS; рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог — **`FAIL`** (блокер: фокус в поле добавления после отмены удаления подписки в
Firefox).
