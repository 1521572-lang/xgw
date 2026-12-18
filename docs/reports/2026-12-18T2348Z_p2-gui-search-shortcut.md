# ThinkCentre · P2 · Повторный Ctrl+F в поиске серверов Qt

Проверено поведение поиска серверов Qt при повторном нажатии Ctrl+F, когда курсор уже
находится в поле поиска: весь действующий запрос должен выделиться, а следующий ввод —
заменить его и обновить список стран. Кандидат `405825e5` меняет `vpn_ui/xgw/window.py`,
`vpn_ui/xgw/sidebar.py` и `tests/test_vpn_ui_dashboard.py`. Проверены три точки входа:
широкое окно (`wide-shortcut`), компактная панель через Ctrl+F (`compact-shortcut`) и
компактная панель через кнопку поиска (`compact-button`).

В одноразовой Noble VM без сети (offscreen и X11 через `xvfb-run` + `dbus-run-session`):

- **`BASELINE`** (родитель `b9430ea1` с файлом теста кандидата): **3 failed, 0 passed**
  (10,25 с), RC=1 — падают все три параметра
  `test_search_shortcut_reselects_current_query`: после установки курсора в конец «DE» и
  повторного Ctrl+F `selectedText()` остаётся пустым (ожидалось «DE»); при вводе «NL»
  запрос становится «DENL», список стран пуст.
- **`TARGET`** (кандидат, offscreen): **3 passed** (5,95 с), RC=0.
- **`DASHBOARD`** (кандидат, offscreen): **77 passed** (1:48), RC=0.
- **`WINDOW`** (кандидат, offscreen): **9 passed** (23,29 с), RC=0.
- **`SIDEBAR`** (кандидат, offscreen): **40 passed** (14,69 с), RC=0.
- **`X11`** (кандидат, `xcb`): **9 passed** (38,90 с), RC=0 — три случая поиска + шесть
  сценариев возврата фокуса из узкой панели (`test_compact_server_pane_restores_focus`).
- **`DIAG_PARENT` / `DIAG_TARGET`**: по 3/3 вспомогательных диагностических прогона
  (8,88 с и 6,14 с); `REPRO_SHORTCUT=PASS`.

**Ноль действий на шлюзе подтверждён:** фикстура `dashboard` проверяет `posts == []` при
завершении каждого теста; все прогоны и диагностика выполнены только на тестовом
`XgwBridge`/`GuardedApiClient`, изменяющих запросов не отправлялось. `PIN`, `IMAGE`,
`PACKAGES`, `BASELINE`, `TARGET`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`, `SHUTDOWN` —
**PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-search-shortcut-2026-12-18-405825e5` |
| SHA ТЗ (коммит публикации карточки) | `914a90fbca7efc2bb7d6b6af21220a8a90567bf4` |
| Предыдущий отчёт очереди (23:08 UTC) | `36c3f72837885f52b413ccf7d9b7cb59c626eb35` — `2026-12-18T2308Z_p1-gui-location-scroll-readiness.md`, входит в ТЗ |
| Кандидат | `405825e583faf9abb9f172b9ed2b89cfdc725344` |
| Родитель и предок бандла | `b9430ea1f84bcc734df2f5c183c5e0d934da9d45` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-search-shortcut-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `bc1d4e0501d93876f24c021250548c1c96e124299051d3369645047792beb0ee` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `4e97668446aa9e1c2a8e6df73dc6a771f73a52f350b595e46031b7ea92bffda7`; изменены 3 файла: `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/sidebar.py`, `vpn_ui/xgw/window.py` (список — `1f722ab32aa43edc981e79186bda31c6bf08eed3914d9a56d2c13a75553969e7`); сверен на хосте и в госте |
| SHA-256 parent.tar | `63d41abbd40b3c30f42ccb5ce0552220dd2d75a2509aeb601b7bd61187200623` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2, Xvfb 21.1.12, dbus 1.14.10; `boot_id` `c99c0c98-4e43-46d3-975b-7328848a1016` |

## Результаты по фазам

| Фаза | Итог | Счётчик / основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `report`, `shutdown` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 3 ожидаемых файла; SHA-256 `candidate.tar`, `parent.tar` и `sources.sha256` сверены на хосте и в госте |
| `IMAGE` | **PASS** | `qemu-img check` — 0 ошибок: 1,97 % после подготовки, 2,79 % после прогона; SHA-256 принятого qcow2 совпал до и после; гость без сети (`-nic none`, только `lo`), входы на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`) |
| `PACKAGES` | **PASS** | `PACKAGES=PASS` в измерительном госте; для X11 в одноразовую копию с временной сетью установлены `xvfb 21.1.12`, `dbus-x11 1.14.10`, `xauth 1.1.2`, `dbus 1.14.10`, `libxcb-cursor0 0.1.4`, `libxcb-xinerama0 1.15`, `libxkbcommon-x11-0 1.6.0`, `libegl1`/`libgl1 1.7.0`, `libxcb-icccm4 0.4.1`, `libxcb-image0 0.4.0`, `libxcb-keysyms1 0.4.0`, `libxcb-render-util0 0.3.9`, `libxcb-shape0 1.15`, `libxcb-xkb1 1.15`, `libxkbcommon0 1.6.0`, `libxcb-randr0 1.15`, `libxcb-sync1 1.15`, `libxcb-xfixes0 1.15`, `libxcb-glx0 1.15`, `libfontconfig1 2.15.0`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~3 мин 39 с |
| `BASELINE` | **PASS (воспроизведение дефекта)** | **3 failed, 0 passed** (10,25 с), RC=1: `[wide-shortcut]`, `[compact-shortcut]`, `[compact-button]` — `assert search.selectedText() == "DE"` не выполняется, выделение пустое |
| `TARGET` | **PASS** | **3 passed** (5,95 с), RC=0 |
| `DASHBOARD` | **PASS** | **77 passed** (1:48), RC=0 |
| `WINDOW` | **PASS** | **9 passed** (23,29 с), RC=0 |
| `SIDEBAR` | **PASS** | **40 passed** (14,69 с), RC=0 |
| `X11` | **PASS** | **9 passed** (38,90 с), RC=0 — три случая поиска + шесть сценариев возврата фокуса |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~6,9 с; итоговый чистый запуск от старта QEMU до выхода ~5 мин 16 с |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не затрагивался; установка не выполнялась |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `BASELINE` и кандидат: фокус, выделение и ввод

Диагностический прогон повторил каждый сценарий на обеих ревизиях. Во всех случаях перед
повторным Ctrl+F: фокус — в поле поиска (`search`), курсор в конце запроса (`cursor=2`),
текст «DE», выделения нет (`selected=""`, `has_selection=false`). Открытие поиска:
`wide-shortcut` — широкое окно, фокус переведён с кнопки настроек по Ctrl+F; в поле
`search`, текст «DE»; `compact-shortcut` — компактная панель, Ctrl+F с кнопки настроек,
панель раскрыта, фокус в `search`; `compact-button` — компактная панель, нажатие кнопки
поиска (`compact_nav:search`), панель раскрыта, фокус в `search`. После первого открытия
в `wide-shortcut` и `compact-shortcut` запрос уже выделен; затем курсор переставлен в
конец, выделение снято.

| Параметр | Родитель: после второго Ctrl+F | Родитель: после ввода «NL» | Кандидат: после второго Ctrl+F | Кандидат: после ввода «NL» |
| --- | --- | --- | --- | --- |
| `wide-shortcut` | фокус `search`; `cursor=2`; текст «DE»; `selected=""`; `has_selection=false` | текст **«DENL»**; `groups=[]`; `selected=""` | фокус `search`; `cursor=2`; текст «DE»; **`selected="DE"`**; `has_selection=true` | текст **«NL»**; **`groups=["NL"]`**; `selected=""` |
| `compact-shortcut` | фокус `search`; `cursor=2`; текст «DE»; `selected=""`; `has_selection=false` | текст **«DENL»**; `groups=[]`; `selected=""` | фокус `search`; `cursor=2`; текст «DE»; **`selected="DE"`**; `has_selection=true` | текст **«NL»**; **`groups=["NL"]`**; `selected=""` |
| `compact-button` | фокус `search`; `cursor=2`; текст «DE»; `selected=""`; `has_selection=false` | текст **«DENL»**; `groups=[]`; `selected=""` | фокус `search`; `cursor=2`; текст «DE»; **`selected="DE"`**; `has_selection=true` | текст **«NL»**; **`groups=["NL"]`**; `selected=""` |

Итог по родителю: повторный Ctrl+F в уже сфокусированном поиске не выделяет запрос —
`selectedText()` пуст (`has_selection=false`), курсор остаётся в конце; ввод «NL»
дописывает строку до «DENL», и список стран пуст. В сценарии `compact-button` при
открытии кнопкой запрос также не выделен (`selected=""`), тогда как после Ctrl+F при
открытии выделение было; на кандидате все три точки входа дают одинаковый результат.

На кандидате повторный Ctrl+F выделяет весь запрос («DE», `has_selection=true`), а
следующий ввод заменяет его на «NL»; список показывает страны `["NL"]`. Поведение
одинаково в широком окне, компактной панели через Ctrl+F и через кнопку поиска, в
offscreen и X11.

## Проверки из карточки

- **Повторный Ctrl+F при фокусе в поиске:** выделяется весь действующий запрос;
  следующий ввод заменяет его и обновляет список стран — подтверждено в трёх сценариях.
- **Три точки входа:** широкое окно, компактная панель через Ctrl+F и через кнопку
  поиска; на родителе все три падают, на кандидате все три проходят.
- **Регрессии:** `DASHBOARD` 77/77, `WINDOW` 9/9, `SIDEBAR` 40/40; `X11` 9/9 — три случая
  поиска и шесть сценариев возврата фокуса из узкой панели.
- **Ноль действий на шлюзе:** фикстура `dashboard` проверяет `posts == []`; изменяющих
  запросов не отправлялось; диагностика только читает состояние.

## Изоляция, сохранность и рабочий шлюз

Принятый qcow2 скопирован в одноразовый оверлей. Зависимости X11/XCB поставлены только в
одноразовую копию с временным сетевым адаптером; измерительный гость запущен с
`-nic none` (только `lo`), входы (`candidate.tar`, `parent.tar`, `sources.sha256`) — на
отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`);
SHA-256 входов сверены до и после (`FINAL_INPUT_SHA=0`). Файл теста кандидата установлен
в копию родителя только для прогона `BASELINE`. Логи и JUnit всех прогонов, включая
диагностику фокуса и выделения, сохранены локально. Принятый образ не менялся, финальный
`qemu-img check` — 0 ошибок. Временные диски, seed, оверлей, распакованные исходники и
pin-каталог удалены.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `405825e5` обеспечивает выделение всего действующего запроса при повторном
Ctrl+F в сфокусированном поиске и замену его следующим вводом с обновлением списка стран.
На родителе воспроизведены три отказа: повторный Ctrl+F не выделяет «DE» во всех трёх
сценариях (`wide-shortcut`, `compact-shortcut`, `compact-button`), ввод «NL» даёт «DENL»
и пустой список стран. На кандидате `TARGET` 3/3, `DASHBOARD` 77/77, `WINDOW` 9/9,
`SIDEBAR` 40/40, `X11` 9/9; после повторного Ctrl+F выделено «DE», после ввода «NL» —
текст «NL» и страны `["NL"]`; запросов на изменение шлюза нет. Гость выключен штатно,
принятый образ и входы не изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.
