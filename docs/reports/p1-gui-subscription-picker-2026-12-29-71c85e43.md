# ThinkCentre · P1 · Выбор второй подписки и подпись пустого каталога Qt (итог: PASS)

**Итог: PASS.** В офлайн-VM Qt кандидат `71c85e43…` прошёл все проверки: **TARGET 8/8,
DASHBOARD 106/106, SIDEBAR 44/44, WINDOW 9/9, MAP 1/1, LISTING 13/13, BUILTIN 3/3,
ACCESS 2/2, X11 18/18**, **178 уникальных идентификаторов**, пропусков нет; `PRIOR_XML`
105/105 (прежний DASHBOARD без нового сценария picker). На родителе воспроизведены ровно
**2 ожидаемых расхождения**: отсутствие указателя `1/2` у первого источника в новом
сценарии выбора подписки и строчная подпись `«серверов нет»` вместо `«Серверов нет»`.
Кандидат исправил оба: `1/2`/`2/2` и подсказка о выборе другой подписки работают, выбор
второй подписки с нулём ответов сохраняется после свежего ответа, а `«Серверов нет»`
восстановлено без изменения существующего WINDOW-теста. Окружение совпало с принятым
стендом, образ не изменён, гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`).
`DIRECTORY=NOT_RECHECKED`; `prior_directory=TWO_CONFIGURED` — по предыдущему отчёту
([MD](https://github.com/1521572-lang/xgw/blob/3cd394fe706e79030e67fa01e20842ef753aeca1/docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md),
[JSON](https://github.com/1521572-lang/xgw/blob/3cd394fe706e79030e67fa01e20842ef753aeca1/docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.json)).
Рабочий шлюз и окно не затрагивались: `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-gui-subscription-picker-2026-12-29-71c85e43` |
| task_sha / task_sha256 | `555efb8a6e03071331b4f7de72666df3b8816e54` / `54adaa05042f693d35231945ab815877cc4abd6b760b9d7834a006a538012b42` |
| candidate / parent | `71c85e435fd675504385b784789e14ffb08782b5` / `cbe58946a6cb4c5f5d86fe843351f182f97cb4d8` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/gui-subscription-picker-20261229` / `f3018410e3ee8ca96d6975a6a62e10a395f750b44e6979a22fac940c88115d75` |
| candidate_tar / parent_tar | `6a53e7f94be9ff865b1f22036400ff2e9311b955c67d4a2ec49b02ab5914b8e0` / `c1a30c1e0f143321ec2743b3c4184cb5fcdc972f6617cd164b7ed5253f41409f` |
| files / gui / delta / names | `0e20a70d…` (4) / `42f64410…` (3 Qt) / `eee1e64b…` (7) / `5c363e68…` (39) |
| prior_report_sha / MD / JSON | `3cd394fe706e79030e67fa01e20842ef753aeca1` / `89acbab825bbf077d5a8637988004ae22513380666592d8ead06a94fddb76815` / `71a35197a2f82914bd36811b6a322d107fd7711877044996a0e2f89d7bc3f737` |
| Время | `started_at_utc=2026-12-29T19:43:00Z`, VM `19:44:18–19:54:54Z`, `finished_at_utc=2026-12-29T19:57:26Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `71c85e43…`; от цели
  `0←104`, от R2-основы `cf36f302…` — `0←44`. Кандидат меняет 4 файла:
  `src/xgw/gui/listing.py`, `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/catalog.py`,
  `vpn_ui/xgw/sidebar.py`; R2→кандидат (7 файлов) совпадает с прежним дифом; бандл, архивы,
  `files/gui/delta/names`, `shutdown.py` и прежние отчёты сверены.
- **INPUTS=PASS:** 7 входов — `candidate.tar` `6a53e7f9…`, `parent.tar` `c1a30c1e…`,
  `gui` `42f64410…`, `delta` `eee1e64b…`, `names` `5c363e68…`, `prior.xml` `f57080b5…`
  (DW-протокол 105/105), `sources.sha256` `b5cb5fd5…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; `qemu-img check`
  без ошибок; исходный образ не изменён.
- **PACKAGES=PASS:** `OFFLINE_GUEST=PASS`, `PACKAGES=PASS`; хеш окружения `cac36309…`
  идентичен принятому стенду, расхождений нет; Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1,
  Qt 6.4.2, ядро 6.8.0-155.

## BASELINE = PASS (2 ожидаемых отказа)

Родительское дерево с единственным перенесённым `tests/test_vpn_ui_dashboard.py`;
`tests/test_vpn_ui_window.py` у ревизий совпадает. `BASELINE`: **2 failed, 0 passed**,
`RC=1`; ошибок импорта, фикстур, окружения или Qt нет.

| Сценарий | Первое несовпадение на родителе | Причина |
| --- | --- | --- |
| `test_subscription_picker_shows_both_catalogs_with_one_reply` | ожидалось `1/2 · <имя> · отвечают 1`, получено `<имя> · отвечают 1` | у первого источника нет указателя `1/2` — счётчик и выбор второй подписки отсутствуют |
| `test_sidebar_source_note_reserves_wrapped_height` | ожидалось `Серверов нет`, получено `серверов нет` | прежняя подпись пустого каталога начинается со строчной буквы |

## Результаты кандидата

| Фаза | Результат | Время | Содержание |
| --- | --- | --- | --- |
| TARGET | **8/8 PASS** | 15,41 с | 5 сценариев видимости источников + builtin + каталог подписок + новый picker |
| DASHBOARD | **106/106 PASS** | 247,41 с | карточка, тег, история, каталог и выбор подписок |
| SIDEBAR | **44/44 PASS** | 20,17 с | список, счётчики, подписи |
| WINDOW | **9/9 PASS** | 34,71 с | прежний тест высоты/подписи без изменений — `«Серверов нет»` восстановлено |
| MAP | **1/1 PASS** | 6,82 с | карта и страна подтверждённого сервера |
| LISTING | **13/13 PASS** | 5,98 с | списки, скрытые/пустые подписки, ручные ссылки, пул |
| BUILTIN | **3/3 PASS** | 7,89 с | встроенный Qt, мобильная группа, подписи |
| ACCESS | **2/2 PASS** | 10,01 с | скрытие мёртвых/устаревших, счётчик свежих ответов |
| X11 | **18/18 PASS** | 45,67 с | 8 TARGET + оба прежних расхождения + прежние 16 проверок |
| BASELINE | **2 failed** (ожидаемо) | 21,14 с | `RC=1`; причины выше |

- **`steps.log`:** `BASELINE RC=1`, все остальные фазы `RC=0`; `contract-check` выполнен
  штатно и полностью: `TARGET 8`, `DASHBOARD 106`, `SIDEBAR 44`, `WINDOW 9`, `MAP 1`,
  `LISTING 13`, `BUILTIN 3`, `ACCESS 2`, `X11 18`, `UNIQUE 178`, `PRIOR_XML=PASS 105/105`.
- **Уникальные идентификаторы:** 178 = `DASHBOARD 106 + SIDEBAR 44 + WINDOW 9 + MAP 1 +
  LISTING 13 + BUILTIN 3 + ACCESS 2`; эти семь наборов попарно не пересекаются; TARGET (8)
  и X11 (18) — подмножества объединения.
- **Точные пересечения:**
  - TARGET ∩ DASHBOARD = 2 (каталог подписок, picker); TARGET ∩ LISTING = 5;
    TARGET ∩ BUILTIN = 1; TARGET ∩ X11 = 8; остальные пересечения TARGET пусты;
  - X11 = 8 TARGET + `window_case` + 7 `test_hidden_server_cannot_be_current` +
    `test_mobile_group_stays_separate_and_restores_subscription_filter` +
    `test_map_tracks_a_pin_change_and_restoration_from_gateway_state`;
    X11 ∩ DASHBOARD = 10, X11 ∩ WINDOW = 2, X11 ∩ LISTING = 5, X11 ∩ BUILTIN = 1;
  - BASELINE = {picker, `window_case`} (2); picker ∈ TARGET ∩ DASHBOARD ∩ X11;
    `window_case` ∈ WINDOW ∩ X11;
  - PRIOR_XML 105 = DASHBOARD 106 − picker; прежние идентификаторы совпали, все passed.

## Проверенное поведение

- В «Странах» при двух настроенных подписках с непустыми каталогами и одном отвечающем
  источнике появляется указатель `1/2`; в узком окне проверены указатель, имя и подсказка о
  выборе другой подписки. В списке выбирается второй источник с 0 ответов; после свежего
  ответа выбор сохраняется как `2/2`, появляются его строки. Переход в «Подписки» (Ctrl+3)
  показывает обе строки и выделение выбранной подписки.
- Ручные ссылки, убранная запись, общий мобильный сервер и бесплатный пул не увеличивают
  число подписок; общий мобильный узел учитывается по одному разу у каждой подписки;
  обычная выдача не получает мобильные узлы. После удаления первой подписки из снимка
  вторая остаётся выбранной, дробь и подсказка исчезают.
- Прежняя подпись `«Серверов нет»` восстановлена изменением регистра в
  `src/xgw/gui/listing.py`; существующий `test_vpn_ui_window.py` не изменялся и прошёл
  (9/9), включая обе темы и высоту подсказки при 280→200→280.
- Ответы и смена состава моделировались только подачей фиктивных снимков; реальный опрос
  не инициировался, POST-запросов нет. Все перечисленные действия покрыты прошедшими
  сценариями `test_subscription_picker_shows_both_catalogs_with_one_reply`, LISTING,
  BUILTIN, ACCESS, DASHBOARD, SIDEBAR, WINDOW, MAP и X11.

## Изоляция и SHUTDOWN

- KVM, 4 vCPU, 4096 МБ, `-nic none`, входной диск ro, отдельный диск результатов, без
  общих каталогов; сеть в госте отсутствует, новый instance-id; тесты в одном сеансе
  обычного пользователя; `--prepare-offline-guest` только внутри офлайн-гостя.
- Гость выключен штатно: `QEMU_RC=0`, `SHUTDOWN=PASS` (`guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` без
  ошибок; принятый образ не изменён. Серийный журнал и XML сохранены приватно; локально
  сохранены `DASHBOARD.xml` и `WINDOW.xml` для следующей сверки.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`BASELINE=PASS` (2 ожидаемых отказа), `TARGET=PASS` 8/8, `DASHBOARD=PASS` 106/106,
`SIDEBAR=PASS` 44/44, `WINDOW=PASS` 9/9, `MAP=PASS` 1/1, `LISTING=PASS` 13/13,
`BUILTIN=PASS` 3/3, `ACCESS=PASS` 2/2, `X11=PASS` 18/18, `PRIOR_XML=PASS` 105/105,
`SHUTDOWN=PASS`, `OVERALL=PASS`. `DIRECTORY=NOT_RECHECKED`;
`prior_directory=TWO_CONFIGURED`. Рабочий шлюз и окно не затрагивались:
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Для установки R3
нужны отдельное согласование владельца, свежий строгий преддопуск, проверенная копия и
возврат к R2 при отказе.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / серийный журнал | `b26c97d1…` / `1b80a6be…` / `aecfaa42…` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `a20aaa23…` / `b766c513…` |
| `environment.txt` / `PACKAGES.log` | `cac36309…` / `4079db5b…` |
| `TARGET.xml` / `LISTING.xml` / `BUILTIN.xml` / `ACCESS.xml` | `df5556c8…` / `923f9e87…` / `98292d7a…` / `9b7f34d4…` |
| `DASHBOARD.xml` / `SIDEBAR.xml` / `WINDOW.xml` / `MAP.xml` / `X11.xml` | `464254bf…` / `8e55d6a0…` / `d9e1abfc…` / `59ab9f1f…` / `f31e2c93…` |
| `BASELINE.xml` / `steps.log` / `contract-check.log` | `2938fcfe…` / `5ae3df58…` / `b4f056eb…` |
| `sources.sha256` | `b5cb5fd5…` |
