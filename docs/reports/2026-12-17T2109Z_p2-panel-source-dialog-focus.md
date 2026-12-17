# ThinkCentre · P2 · Фокус после диалогов подписок и ссылок

Проверка возврата клавиатурного фокуса после диалогов подписок и ссылок в локальной
демо-панели. Firefox `162.0` прошёл все сценарии, включая новые проверки диалогов
(`SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS=PASS`). Chromium `160.0.8195.19` прошёл
прежние проверки, контроль диалогов на прежней панели и оба сценария фокуса списков, но
**не прошёл** новый сценарий фокуса после диалога редактирования подписки: после Escape
фокус остался на `BODY` вместо кнопки «Изменить подписку Проверочная». Первая
незавершённая фаза — `CHROMIUM`, сценарий `check_subscription_dialog_focus`; причина
диагностирована (в Chromium в момент события `close` активным элементом ещё остаётся
`INPUT#edit-sub-ua`, поэтому условие `restoreListFocus` не восстанавливает фокус).
`PIN`, `NODE`, `REGRESSION`, `CACHE`, `FIREFOX`, `SHUTDOWN_FIREFOX`,
`SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` — **PASS**; `CHROMIUM` — **FAIL**; рабочий шлюз не
менялся — **`APPLY=SKIPPED`**. Итог — **`FAIL`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-source-dialog-focus-2026-12-17-2766f2e9` |
| SHA ТЗ (коммит публикации карточки) | `9082824544e703416df5f543fc813e3caef16eab` |
| Предыдущий отчёт очереди (20:35 UTC) | `4a2878733662868cad702268e7b4ff792c6e1e8f` — `2026-12-17T2035Z_p2-noble-release-web.md`, входит в ТЗ |
| Кандидат | `2766f2e96dc5afaa1b80353c14967c168453fab9` |
| Родитель и предок бандла | `6c50e8372f42332392211fddb50f4923554d2e45` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-focus-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `7212f01b7239c8a294b45159bff1a2c248656aa42948de2a793b8788463fbaba` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e864dfef82fccfad04643a7919690d4fc2a9320237e41936aa856d0101839818` — сверен на хосте и в гостях; изменены 2 файла: `src/xgw/ui/app.js`, `tests/panel_server_tabs_browser.py` (`1f712dfde9feeb0fa8ee0718a2c02497e7175d8248e75cd4a22af2f19bb456a5`) |
| Контроль диалогов | ревизия `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2`; SHA-256 `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915`; `git diff --exit-code 9607f12a → parent` по `src/xgw/ui` — отличий нет; сверен на хосте и в гостях |
| Контроль вкладок | ревизия `3813c835d623d01432e82e911d01905f2371776f`; SHA-256 `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf`; сверен |
| Контроль списков | ревизия `096cc5a133efba0de550b5d00a6b434d8e923d52`; SHA-256 `list-baseline.tar` `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1`; сверен |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.qcow2 / browser-base.json | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` / `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` — сверены до запуска и после обоих выключений |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, Node.js `v24.22.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `boot_id`: Firefox `ba465b4d-e1b4-43fa-8ebb-62b78e8d92af`, Chromium `1722a316-23a1-49ac-acf4-876c8954de5a` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `dialog_baseline`, `keyboard_baseline`, `list_baseline` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; `candidate.tar`, `dialog-baseline.tar`, `keyboard-baseline.tar`, `list-baseline.tar` и `sources.sha256` совпали; UI родителя побайтно равен принятой панели `9607f12a` |
| `NODE` | **PASS** | 54 tests, **54 pass**, 0 fail, 0 skipped за 873,59 мс (`tests/test_panel_reads_web.cjs`, `tests/test_zapret2_web_refresh.cjs`, хост); `NODE RC=0` |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 skipped за 115,29 с (`tests/test_panel.py` 261 + `tests/test_zapret2_panel.py` 80, хост); `REGRESSION RC=0` |
| `CACHE` | **PASS** | `images.sha256` (принятый qcow2, `browser-base.qcow2`, `browser-base.json`) сверены до запуска; созданы два отдельных дочерних `trial.qcow2` с backing на кеш (`OVERLAY_FIREFOX` 43 с, `OVERLAY_CHROMIUM` 40 с); в обоих гостях `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`, входы смонтированы `ro,relatime` |
| `FIREFOX` | **PASS** | Firefox `162.0`, `boot_id` `ba465b4d-e1b4-43fa-8ebb-62b78e8d92af`; все метки: `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`, `POOL_FOCUS_BASELINE=REPRODUCED`, `POOL_FOCUS=PASS`, `SUBS_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS=PASS`, `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`, **`SOURCE_EDIT_FOCUS=PASS DRAFT=PASS REMOVED_SOURCE_FALLBACK=PASS NO_WRITES=PASS`**, `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`, **`SOURCE_LINK_FOCUS=PASS SAME_LINK=PASS POLL=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`**; `BROWSER_firefox RC=0`; от запуска QEMU до завершения браузерного прогона ~182,4 с, полный цикл ~3 мин 16 с, выключение ~5,4 с; QEMU RC=0 |
| `CHROMIUM` | **FAIL** | Chromium `160.0.8195.19`, `boot_id` `1722a316-23a1-49ac-acf4-876c8954de5a`; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; прошли `BASELINE`, `CANDIDATE`, `TOOLTIPS`, `POOL_STATUS`, `POOL_FOCUS_BASELINE`/`POOL_FOCUS`, `SUBS_FOCUS_BASELINE`/`SUBS_FOCUS`, `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`; **остановка** в `tests/panel_server_tabs_browser.py:310`, `check_subscription_dialog_focus`, на `expect(edit).to_be_focused()` после Escape: `AssertionError: Locator expected to be focused`, фактический активный элемент — `BODY` (не новая кнопка редактирования); `BROWSER_chromium RC=1`; не достигнуты `SOURCE_EDIT_FOCUS=PASS` и оба `SOURCE_LINK_FOCUS*` |
| `SHUTDOWN_FIREFOX` | **PASS** | `qemu-img check` trial — 0 ошибок (0,70 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `SHUTDOWN_CHROMIUM` | **PASS** | `qemu-img check` trial — 0 ошибок (0,40 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0; гость выключился штатно, несмотря на провал браузерной проверки |
| `FINAL_DIGESTS` | **PASS** | после обоих выключений: исходный qcow2 OK, `browser-base.qcow2` OK, `browser-base.json` OK, `candidate.tar` OK, `dialog-baseline.tar` OK, `keyboard-baseline.tar` OK, `list-baseline.tar` OK; `sources.sha256` в гостях сверены до и после; кеш не изменился |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Первая незавершённая фаза — **`CHROMIUM`**; точная причина и фактический активный элемент
приведены ниже.

## Первый блокер CHROMIUM: фокус после Escape в диалоге подписки

Официальный прогон `chromium` (overlay из кеша, `-nic none`, входы `ro`): после успешных
`BASELINE`, `CANDIDATE`, `TOOLTIPS`, `POOL_STATUS`, обоих сценариев фокуса списков и
контрольного `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED` тест перешёл к кандидатскому сценарию
`check_subscription_dialog_focus`:

1. Открыт диалог «Изменить подписку Проверочная», в поле `User-Agent` введён черновик
   `Draft/1.0`; состояние подписки обновилось (`host` изменён), строка подписки
   перерисована; черновик и фокус в редакторе сохранились.
2. Нажата клавиша `Escape`; диалог закрыт, кнопка «Изменить подписку Проверочная» в новой
   строке присутствует (`count=1`, `data-list-action='["edit","Проверочная"]'`), но
   `expect(edit).to_be_focused()` не выполняется за 5 с: `AssertionError`, фактический
   активный элемент — `BODY` (`<body data-empty="0">`). `BROWSER_chromium RC=1`.

Для точной причины выполнена отдельная диагностическая загрузка Chromium `160.0.8195.19`
из того же кеша (новый дочерний образ, `-nic none`, входы `ro`) с воспроизведением того же
сценария и фиксацией `document.activeElement`:

- **до Escape:** активен `INPUT#edit-sub-ua` (поле `User-Agent` в диалоге);
- **в обработчике `close` после обработчика приложения:** активным элементом всё ещё
  остаётся `INPUT#edit-sub-ua` (диалог уже закрыт, `dialogOpen=false`);
- **через 0, 50 и 300 мс после `close`:** активен `BODY`; новая кнопка
  `button[data-list-action='["edit","Проверочная"]']` существует (`EDIT_COUNT=1`), но не
  получает фокус (`EDIT_FOCUSED=False`);
- запросов записи и ошибок нет (`READS=[] WRITES=[] ERRORS=[]`), т.е. POST в новом сценарии
  отсутствует.

Причина — условие в `restoreListFocus` (вызывается из `restoreSourceDialogFocus` в
обработчике `close` диалога):

```
if (!active || (active !== previous && active !== document.body)) return;
```

В Chromium в момент события `close` `document.activeElement` ещё равен
`INPUT#edit-sub-ua`, то есть не `previous` (старая заменённая кнопка) и не `document.body`;
функция выходит без восстановления фокуса, а браузер затем сбрасывает фокус на `BODY`.
В Firefox в том же коде и сценарии `document.activeElement` в этот момент уже `BODY`,
поэтому восстановление на новую кнопку срабатывает, и сценарий проходит (включая черновик и
возврат фокуса). Это воспроизводимое различие Chromium `160.0.8195.19` и Firefox `162.0`
в моменте сброса фокуса при закрытии `dialog`; тест кандидата падает на первом же
диалоговом сценарии в Chromium, поэтому `SOURCE_EDIT_FOCUS=PASS`,
`SOURCE_LINK_FOCUS_BASELINE` и `SOURCE_LINK_FOCUS=PASS` в Chromium не достигнуты. На
прежней панели `9607f12a` оба контрольных сценария в Chromium, как и ожидалось,
воспроизводят потерю фокуса (`SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`; до
`SOURCE_LINK_FOCUS_BASELINE` выполнение не дошло из-за остановки на кандидатском edit).

## Остальные проверки в браузерах

- **Firefox:** кроме нового диалогового сценария, подтверждены все прежние проверки
  (`BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`) и фокус
  обоих списков (`POOL_FOCUS`, `SUBS_FOCUS` = PASS с `OUTSIDE_FOCUS`). В новом сценарии
  редактирования подписки подтверждены сохранение черновика, возврат фокуса к новой кнопке
  редактирования после Escape и переход в поле добавления после отмены удаления исчезнувшей
  подписки. В сценарии ссылок подтверждены возврат фокуса к той же ссылке после
  перестановки строк, сохранение фокуса при следующем опросе и сохранение фокуса в поле
  добавления при исчезновении строки; записей нет.
- **Chromium:** до места остановки подтверждены те же прежние проверки и фокус списков;
  `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED` (потеря фокуса на прежней панели) пройден.
  Ошибка относится именно к кандидатскому восстановлению фокуса после закрытия диалога
  редактирования подписки.

## Подготовка, изоляция и сохранность

Принятый кеш `browser-base.qcow2` (SHA-256 `41128ebe…`) и запись `browser-base.json`
(`f3e284ff…`) использованы без изменений; для каждого браузера создан отдельный дочерний
`trial.qcow2` (43 с и 40 с). Входы (`candidate.tar`, `dialog-baseline.tar`,
`keyboard-baseline.tar`, `list-baseline.tar`, `sources.sha256`) переданы отдельным ext4-диском,
подключённым к QEMU с `readonly=on`, и смонтированы в гостях с `ro` (`INPUTS_OPTIONS=ro,relatime`).
Оба гостя запущены с `-nic none` (только `lo`), использовали браузеры из кеша, без установки
Playwright/браузеров. После обоих выключений все SHA-256 (исходный qcow2, кеш, четыре tar)
совпали; кеш оставлен локально для следующих прогонов.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после; временные диски, seed, trial-образы, диагностический образ, распакованные исходники
и кандидат удалены; кеш сохранён. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `2766f2e9` реализует возврат фокуса после диалогов подписок и ссылок, сохранение
черновика и переход в поле добавления при исчезновении источника. На хосте `NODE` 54/54 и
`REGRESSION` 341/341; Firefox `162.0` прошёл как прежние проверки, так и оба новых
диалоговых сценария (`SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS=PASS`). Chromium
`160.0.8195.19` прошёл прежние проверки и фокус списков, но **не прошёл** новый сценарий
после закрытия диалога редактирования подписки: при `close` активным элементом ещё остаётся
`INPUT#edit-sub-ua`, поэтому `restoreListFocus` выходит без восстановления, и после Escape
фокус оказывается на `BODY` вместо новой кнопки редактирования. Первая незавершённая фаза —
`CHROMIUM`; `SOURCE_EDIT_FOCUS=PASS` и сценарии ссылок в Chromium не достигнуты. Остальные
фазы, выключение обоих гостей и сохранность кеша/входов — PASS; рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`FAIL`** (блокер: фокус после `Escape` в диалоге подписки в
Chromium).
