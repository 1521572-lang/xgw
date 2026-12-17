# ThinkCentre · P2 · Фокус при обновлении серверов подписок

Проверка клавиатурного фокуса в списке серверов подписок при фоновом обновлении. На
родителе после изменения приоритета в пришедшем снимке фокус с комбобокса теряется
(`SUBS_FOCUS_BASELINE=REPRODUCED`), на кандидате `2e945035` приоритет обновляется, а фокус
остаётся на том же элементе (`SAME_CONTROL=PASS`); когда строка исчезает (сервер стал
`skipped`), фокус переходит на активную вкладку «Подписки» (`FALLBACK=PASS`); запросов
списка FreePool и записей/POST в сценарии подписок нет (`NO_WRITES=PASS`). Механизм
удержания фокуса вынесен в общий для списков подписок и FreePool; прежние проверки
`POOL_FOCUS` (включая сохранение внешнего фокуса) и `POOL_STATUS`, а также клавиатурные
вкладки и подсказки прошли в обоих браузерах. `NODE` 54/54, `REGRESSION` 341/341.
`PIN`, `IMAGE`, `PACKAGES`, `NODE`, `REGRESSION`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN` —
**PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-subscription-refresh-focus-2026-12-17-2e945035` |
| SHA ТЗ (коммит публикации карточки) | `8b69219d2151c7348ad2722176de8b40733dd5af` |
| Предыдущий отчёт очереди | `2a58083c7818c5efa1f8d1997b913ea805bc8c1b` — `2026-12-17T1753Z_p2-panel-freepool-refresh-focus.md`, входит в ТЗ |
| Кандидат | `2e945035091d318b6206da5da97a7527827a8ad1` |
| Родитель и предок бандла | `3ff26cc05ffc633acfeca6c3e28349dfb934c939` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-subscription-refresh-focus-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `5a31b3975ec027dda90b94ef76a8adeaf8e64526f06e22a66afa2976d81c43e8` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a51c6650f09a31edaf271a2b8514a2171a5dd9840eea8665f1fb9e5509297b1b` — сверен на хосте и в госте |
| SHA-256 parent.tar | `8f76939d63c67c22021ae206d3547b5d6da532a1541082ff37d35c15fc59ff1c` — только `src/xgw/ui/index.html` и `src/xgw/ui/app.js`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `1f712dfde9feeb0fa8ee0718a2c02497e7175d8248e75cd4a22af2f19bb456a5` — 2 файла: `src/xgw/ui/app.js`, `tests/panel_server_tabs_browser.py` |
| Контрольная версия клавиатурных вкладок | `3813c835d623d01432e82e911d01905f2371776f` — два ресурса панели; SHA-256 `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` сверен на хосте и в госте |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, Node.js, Playwright `1.66.0` (wheel `1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143`), Firefox `162.0`, Chromium `160.0.8195.19`; `qemu-img` 8.2.2; `boot_id` измерительного гостя `a65b9d74-a4b9-49d9-bf3c-10108e28d462` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}`, `3813c835^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; `candidate.tar`, `parent.tar` (только HTML/JS), `keyboard-baseline.tar` и `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` после подготовки браузеров и после измерительного прогона — 0 ошибок (итог 12,89 % allocated) |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измерительный гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `NODE` | **PASS** | 54 tests, **54 pass**, 0 fail, 0 skipped за 3,54 с (`tests/test_panel_reads_web.cjs`, `tests/test_zapret2_web_refresh.cjs`); `NODE RC=0` |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 errors, **0 skipped** за 177,60 с (2:57): `tests/test_panel.py` 261, `tests/test_zapret2_panel.py` 80 |
| `FIREFOX` | **PASS** | Firefox `162.0`, `BROWSER_firefox RC=0`: `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`; `POOL_FOCUS=PASS SAME_ACTION=PASS FALLBACK=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`; **`SUBS_FOCUS_BASELINE=REPRODUCED`**; **`SUBS_FOCUS=PASS SAME_CONTROL=PASS FALLBACK=PASS NO_WRITES=PASS`** |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `BROWSER_chromium RC=0`: те же метки, включая `POOL_FOCUS` (в том числе `OUTSIDE_FOCUS`), `SUBS_FOCUS_BASELINE=REPRODUCED` и `SUBS_FOCUS=PASS SAME_CONTROL=PASS FALLBACK=PASS NO_WRITES=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU измерительного прогона завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (18:29:51Z) до `reboot: Power down` около 4,5 с; от запуска QEMU до выхода около 5 мин 47 с |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует. Первой незавершённой
проверки фокуса нет: все сценарии в обоих браузерах прошли.

## Что изменено и что подтверждено

Кандидат `2e945035` меняет `src/xgw/ui/app.js` и `tests/panel_server_tabs_browser.py`:

- введён общий механизм `focusedListItem(list)` / `restoreListFocus(list, previous, tabName)`:
  запоминается активный элемент внутри списка, после перерисовки ищется элемент с тем же
  `data-list-action` (ровно один видимый и доступный); если его нет — фокус переходит на
  вкладку `tab-<tabName>`; если пользователь уже переместил фокус вне списка, он не
  забирается;
- `data-list-action` получили элементы списка подписок: выбор ядра, приоритет, переключатель
  включения/отключения, кнопка «Выбрать» (pin), кнопка удаления, а также кнопка «Вернуть» в
  списке убранных; `renderServers` и `renderRemoved` сохраняют и восстанавливают фокус;
- механизм FreePool переведён с отдельных `data-pool-action`/`restorePoolFocus` на общий
  (`data-list-action` / `restoreListFocus`), поэтому сохранены прежние проверки фокуса
  FreePool, включая сохранение внешнего фокуса (`OUTSIDE_FOCUS`).

Сценарий `check_subscription_focus_refresh` в каждом браузере (отдельный контекст):

- **Родитель (`subscription-focus-baseline` = UI родителя):** в состоянии подписок одна
  строка с приоритетом `medium`; фокус ставится на комбобокс «Приоритет Проверочный»; в
  фоновом обновлении `priority` становится `high`; значение обновляется, но фокус с
  комбобокса теряется — `SUBS_FOCUS_BASELINE=REPRODUCED`.
- **Кандидат, сохранение того же элемента (`SAME_CONTROL`):** после обновления приоритета
  (`medium` → `high`) значение в комбобоксе обновляется, фокус остаётся на том же
  комбобоксе.
- **Кандидат, исчезновение элемента (`FALLBACK`):** после перевода строки в `skipped`
  комбобокс приоритета исчезает из списка, фокус переходит на активную вкладку `#tab-subs`.
- **Отсутствие запросов FreePool и POST (`NO_WRITES`):** в сценарии подписок `reads`
  (`/api/pool`) пусты, `writes` пусты, JS-ошибок нет; `SUBS_FOCUS=PASS SAME_CONTROL=PASS
  FALLBACK=PASS NO_WRITES=PASS` в Firefox и Chromium.
- **Сохранение FreePool:** сценарий `check_pool_focus_refresh` на кандидате печатает
  `POOL_FOCUS=PASS SAME_ACTION=PASS FALLBACK=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`
  (фокус остаётся на той же кнопке действия, при исчезновении уходит на `#tab-pool`, при
  фокусе на `#pool-refresh` не забирается; 4 GET `/api/pool`, без POST);
  `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`, прежние клавиатурные вкладки
  (`baseline.tar` из `3813c835`) и подсказки также прошли. Первой незавершённой проверки
  элемента и значения фокуса нет.

## Подготовка браузеров и завершение гостя

Подготовка браузеров выполнена в одноразовой копии принятого qcow2 с временным сетевым
адаптером (`e1000`, user-mode NAT; затем сеть отключена): `apt-get update` и
`apt-get install -y python3-venv` — RC=0; колесо Playwright `1.66.0`
(`playwright-1.66.0-py3-none-manylinux1_x86_64.whl`, SHA-256 `1c761e39…`) сверено и
установлено; `playwright install-deps` и `playwright install` для `firefox` и `chromium` —
все четыре вызова RC=0 с первой попытки; `BROWSER_SETUP=PASS`, загружены `firefox-1586`,
`chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013` (~1,3 ГБ). Подготовительный
QEMU завершился штатно (код 0) примерно за 11 мин 26 с; `qemu-img check` — 0 ошибок. При
выключении подготовительной копии `unattended-upgrades.service` задержал poweroff примерно
на 175 с (в пределах 180 с), после чего гость выключился штатно; на измерительный прогон это
не повлияло.

Измерительный гость запущен на той же копии без сетевого адаптера (только `lo`); входы
(`candidate.tar`, `parent.tar`, `keyboard-baseline.tar`, `sources.sha256`) переданы на диске
только для чтения, SHA-256 сверены до и после (`FINAL_INPUT_SHA_RC=0`). После проверок
отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 18:29:51Z,
`reboot: Power down` примерно через 4,5 с; QEMU завершился с кодом 0, `qemu-img check` — без
ошибок (0 ошибок, 12,89 % allocated), помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера 0/0. Логи Node, JUnit, браузерные журналы и маркеры,
`PACKAGES.log`, журналы подготовки сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, seed/обменные диски, распакованные кандидат/родитель/
клавиатурная база, временные каталоги и venv с браузерами удалены; установка на шлюз не
выполнялась. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `2e945035` вводит общий механизм удержания фокуса в списках подписок и FreePool:
при фоновом обновлении фокус остаётся на том же элементе управления
(`SAME_CONTROL=PASS`), при исчезновении элемента переходит на активную вкладку
(`FALLBACK=PASS`), а при фокусе вне списка не забирается; в сценарии подписок нет запросов
`/api/pool` и записей/POST (`NO_WRITES=PASS`). На родителе фокус после обновления приоритета
теряется (`SUBS_FOCUS_BASELINE=REPRODUCED`). Прежние проверки FreePool (`POOL_FOCUS`,
`POOL_STATUS`), клавиатурных вкладок и подсказок, а также `NODE` 54/54 и `REGRESSION`
341/341 прошли; Firefox `162.0` и Chromium `160.0.8195.19` подтвердили все метки. Гость
выключен штатно, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
