# ThinkCentre · P2 · Возврат фокуса из узкой панели серверов Qt

Проверка навигации в окне шириной 720 px: после `Escape` закрытие узкой панели должно
возвращать клавиатурный фокус кнопке или полю, откуда панель открыли; при недоступной
исходной кнопке — на кнопку раскрытия; при фокусе вне панели — сохранять внешний фокус.
Кандидат `d9592667` меняет `vpn_ui/xgw/window.py` (`set_overlay` запоминает фокус перед
открытием панели и при закрытии восстанавливает его, если фокус всё ещё внутри панели;
недоступный/скрытый предыдущий элемент заменяется `expand_button`; если фокус уже вне
панели, он не трогается) и `tests/test_vpn_ui_dashboard.py`.

В одноразовой Noble VM без сети (offscreen и X11 через `xvfb-run` + `dbus-run-session`):

- **`BASELINE`** (родитель `3d212d0c` с тестом кандидата): **2 failed, 4 passed**
  (6,22 с) — воспроизведение потери фокуса. Падения:
  `test_compact_server_pane_restores_focus[shortcut]` — после `Ctrl+F` с внешней кнопки
  настроек и `Escape` фокус оказался на **`expand_button`**, ожидалась внешняя кнопка
  (`outside`); `test_compact_server_pane_restores_focus[disabled-opener]` — после
  отключения исходной кнопки поиска и `Escape` фокус оказался на **окне** (`window`),
  ожидался `expand_button`. Остальные четыре сценария на родителе уже проходили
  (`expand` → `expand_button`, `search` → `compact_search`, `countries` →
  `compact_countries`, `outside` → `outside`).
- **`TARGET`** (кандидат, offscreen): **6 passed** (9,30 с), RC=0 — все шесть сценариев
  дают ожидаемый элемент фокуса.
- **`DASHBOARD`** (кандидат, offscreen): **70 passed** (30,48 с), RC=0.
- **`WINDOW`** (кандидат, offscreen): **9 passed** (7,32 с), RC=0.
- **`SIDEBAR`** (кандидат, offscreen): **23 passed** (4,24 с), RC=0.
- **`X11`** (кандидат, `xcb`): **8 passed** (7,11 с), RC=0 — шесть сценариев фокуса,
  `test_compact_navigation_and_theme_selection` и
  `test_compact_map_opens_other_country_without_switching`.
- **`DIAG_PARENT` / `DIAG_TARGET`**: по 6/6 вспомогательных диагностических прогонов
  (6,01 с и 9,91 с), подтверждают фактические элементы фокуса в таблице ниже;
  `REPRO_FOCUS_LOSS=PASS` (потеря фокуса на родителе в сценариях `shortcut` и
  `disabled-opener`).

**Запросов на изменение шлюза нет:** фикстура `dashboard` перехватывает `api.act` и в
teardown проверяет `posts == []`; все прогоны (BASELINE, TARGET, DASHBOARD, WINDOW,
SIDEBAR, X11, оба диагностических) завершились с пустым списком изменяющих запросов —
панель работала только на тестовой фикстуре. `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`,
`TARGET`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`, `SHUTDOWN` — **PASS**; рабочий шлюз не
менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-compact-server-focus-2026-12-18-d9592667` |
| SHA ТЗ (коммит публикации карточки) | `d7842da4a1dcfeea4ab23c4a5b01dbbba5c75840` |
| Последний отчёт очереди (11:17 UTC) | `13920e09cff2d3c678a01a052280e9ccd75ac76e` — `2026-12-18T1117Z_p1-gui-packaged-asset-window-readiness.md`, входит в ТЗ |
| Кандидат | `d9592667e0b8e4d9342cf0a1939605959332afca` |
| Родитель и предок бандла | `3d212d0ce00c1bb498c551acb59dd69b7e99b7a8` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-compact-server-focus-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `4d26b6110ca58562f2913f0ce7b65d9b22ac4b8ec3de76c5c5d97b813b0b19f1` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `25b8a2b26eb9bd197682f2a5276007b9ed7e89275c3309ce71464e58a0803852`; изменены 2 файла: `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/window.py` (список — `2606e11221deb65e93464f5c6b7594bbe853c1fefebb7a97753eb52bde2d61f8`); сверен на хосте и в госте |
| SHA-256 parent.tar | `16208300d120b76b968de4fd6574a245805d4389491c8a01ddbf434adacd86fc` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, PyQt6 `6.6.1`, Qt `6.4.2`, Xvfb `21.1.12`, dbus `1.14.10`; `boot_id` `409dab0a-c1b3-4c27-9633-e580e6ce0d83` |

## Результаты по фазам

| Фаза | Итог | Счётчик | Основание / первая причина |
| --- | --- | --- | --- |
| `PIN` | **PASS** | — | карточка и бандл закреплены в коммите ТЗ; `parent`, `report`, `shutdown` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/window.py`; SHA-256 `candidate.tar`, `parent.tar` и `sources.sha256` сверены на хосте и в госте |
| `IMAGE` | **PASS** | 0 ошибок | `qemu-img check` — 0 ошибок: 2,09 % после подготовки, 2,60 % после прогона; SHA-256 принятого qcow2 совпал до и после; гость без сети (`-nic none`, только `lo`), входы на отдельном ext4-диске с `readonly=on`, смонтированы `ro` |
| `PACKAGES` | **PASS** | — | базовые проверки среды `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 2:21.1.12-1ubuntu1.9`, `dbus-x11 1.14.10-4ubuntu4.2`, `xauth 1:1.1.2-1build1`, `dbus 1.14.10-4ubuntu4.2`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `libxkbcommon-x11-0 1.6.0-1build1`, `libegl1 1.7.0-1build1`, `libgl1 1.7.0-1build1`, `libxcb-icccm4 0.4.1-1.1build3`, `libxcb-image0 0.4.0-2build1`, `libxcb-keysyms1 0.4.0-1build4`, `libxcb-render-util0 0.3.9-1build4`, `libxcb-shape0 1.15-1ubuntu2`, `libxcb-xkb1 1.15-1ubuntu2`, `libxkbcommon0 1.6.0-1build1`, `libxcb-randr0 1.15-1ubuntu2`, `libxcb-sync1 1.15-1ubuntu2`, `libxcb-xfixes0 1.15-1ubuntu2`, `libxcb-glx0 1.15-1ubuntu2`, `libfontconfig1 2.15.0-1.1ubuntu2`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~3 мин 2 с |
| `BASELINE` | **PASS (воспроизведение дефекта)** | **2 failed, 4 passed** (6,22 с), RC=1 | `shortcut`: после `Escape` фокус на `expand_button`, ожидалась внешняя кнопка `outside`; `disabled-opener`: после `Escape` фокус на `window`, ожидался `expand_button`; остальные четыре сценария прошли |
| `TARGET` | **PASS** | **6 passed** (9,30 с), RC=0 | все шесть сценариев фокуса — ожидаемый элемент |
| `DASHBOARD` | **PASS** | **70 passed** (30,48 с), RC=0 | полный `tests/test_vpn_ui_dashboard.py` |
| `WINDOW` | **PASS** | **9 passed** (7,32 с), RC=0 | `tests/test_vpn_ui_window.py` |
| `SIDEBAR` | **PASS** | **23 passed** (4,24 с), RC=0 | `tests/test_vpn_ui_sidebar.py` |
| `X11` | **PASS** | **8 passed** (7,11 с), RC=0 | шесть сценариев фокуса + `test_compact_navigation_and_theme_selection` + `test_compact_map_opens_other_country_without_switching`; Xvfb + dbus |
| `SHUTDOWN` | **PASS** | QEMU RC=0 | один `sudo -n systemctl poweroff` (код 0); `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~3,1 с; от запуска QEMU до выхода ~2 мин 32 с |
| `APPLY` | **`SKIPPED`** | — | рабочий шлюз не затрагивался; установка не выполнялась |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Фактический фокус по шести сценариям

Диагностический прогон повторил каждый сценарий на обеих ревизиях и напечатал элемент
фокуса после открытия панели и после `Escape`; те же факты видны в падениях `BASELINE`.

| Сценарий | Открытие | Ожидание после `Escape` | Факт на родителе после `Escape` | Факт на кандидате после `Escape` | Итог родителя |
| --- | --- | --- | --- | --- | --- |
| `expand` (обычное раскрытие) | `expand_button` → фокус в `search_edit` | `expand_button` | `expand_button` | `expand_button` | PASS |
| `search` (поиск) | `compact_search` → `search_edit` | `compact_search` | `compact_search` | `compact_search` | PASS |
| `countries` (страны) | `compact_countries` → `tree` | `compact_countries` | `compact_countries` | `compact_countries` | PASS |
| `shortcut` (`Ctrl+F` из внешней кнопки настроек) | `outside` → `search_edit` | `outside` | **`expand_button`** | `outside` | **FAIL** |
| `disabled-opener` (исходная кнопка поиска отключена) | `compact_search` → `search_edit`, затем disabled | `expand_button` | **`window`** | `expand_button` | **FAIL** |
| `outside` (фокус переведён вне панели) | `compact_search` → `search_edit`, затем `outside` | `outside` | `outside` | `outside` | PASS |

На родителе потеря фокуса воспроизведена в сценарии `shortcut` (фокус ушёл на
`expand_button` вместо внешней кнопки `outside`) и в `disabled-opener` (фокус ушёл на
`window` вместо `expand_button`); `search` и `countries` на родителе уже возвращали
исходную кнопку компактной навигации. Кандидат во всех шести случаях возвращает
ожидаемый элемент; при отключённой исходной кнопке — `expand_button`, при внешнем
фокусе — сохраняет `outside`.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `parent.tar`, `sources.sha256`) — на
отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`);
SHA-256 входов сверены до и после (`FINAL_INPUT_SHA=0`). Файл теста кандидата установлен
в копию родителя только для прогона `BASELINE`. Логи и JUnit всех прогонов, включая
диагностику фокуса, сохранены локально. Принятый образ не менялся, финальный
`qemu-img check` — 0 ошибок. Временные диски, seed, оверлей, распакованные исходники и
pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Запросов на изменение шлюза не было: в тестовой фикстуре `api.act` перехвачен и
`posts == []` проверяется в teardown каждого прогона; панель работала только на фикстуре.
Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `d9592667` исправляет возврат фокуса из узкой панели серверов: при закрытии
панели по `Escape` фокус возвращается кнопке/полю, откуда её открыли; если исходный
элемент отключён или недоступен, фокус переходит на `expand_button`; если фокус уже вне
панели, он сохраняется. На родителе воспроизведены два расхождения (`shortcut`:
`expand_button` вместо внешней кнопки; `disabled-opener`: `window` вместо
`expand_button`), остальные четыре сценария уже проходили. На кандидате `TARGET` 6/6,
`DASHBOARD` 70/70, `WINDOW` 9/9, `SIDEBAR` 23/23, `X11` 8/8; во всех сценариях фокус
после `Escape` совпал с ожидаемым, запросов на изменение шлюза нет. Гость выключен
штатно, принятый образ и входы не изменились, рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.
