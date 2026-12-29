# ThinkCentre · P1 · Подписка без отвечающих серверов в Qt (итог: BLOCKED на WINDOW 8/9)

**Итог: BLOCKED.** В офлайн-VM Qt кандидат `cbe58946…` прошёл TARGET 7/7, LISTING 13/13,
BUILTIN 3/3, ACCESS 2/2, DASHBOARD 105/105, SIDEBAR 44/44, MAP 1/1 и X11 16/16, **177
уникальных идентификаторов**, но **WINDOW остановился на 8/9**: существующий
`test_sidebar_source_note_reserves_wrapped_height` ожидает `«Серверов нет»`, а кандидат
показывает `«серверов нет»` (нижний регистр) для настроенной подписки без серверов. Из-за
этого `WINDOW RC=1`, `contract-check` остановился на проверке WINDOW; `UNIQUE=177` и
`PRIOR_XML=104/104` подтверждены отдельным разбором XML. На родителе воспроизведены все
**7 ожидаемых расхождений** (отсутствие пустых разделов/счётчика подписок); на кандидате —
7/7 TARGET. **DIRECTORY=TWO_CONFIGURED:** в открытом окне рабочего R2 в управлении
подписками видны **2 активные карточки подписок** (обе с ненулевым каталогом) и **1 убранная
запись из config.toml**; второй активной карточки в основном списке не было; ошибок
обновления и нулевого каталога нет; одиночных ссылок нет. Окружение совпало с принятым
стендом; образ не изменён; гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`). Рабочий
шлюз не изменялся: `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-gui-subscription-visibility-2026-12-29-cbe58946` |
| task_sha / task_sha256 | `86f331f35a07f609a637d314463ee66b1b79525f` / `1d0070bbeb52a17d91b32881688e65558bdb434a7abb90f539782ac20328e3d3` |
| candidate / parent | `cbe58946a6cb4c5f5d86fe843351f182f97cb4d8` / `e5a56e9aca6ca595c17d51b4396129e364d6dfed` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/gui-subscription-visibility-20261229` / `898b35bcb07f0456b545b1b6f1bd0ad5c2ebf8257516dc877913d6cb22c3c45a` |
| candidate_tar / parent_tar | `c1a30c1e0f143321ec2743b3c4184cb5fcdc972f6617cd164b7ed5253f41409f` / `d7191e6a2c4efd4ea0aed0c39fbf06563326c147af7d27ccabfd1ee19872a78b` |
| files / gui / delta / names | `ef64724d…` (7) / `d0be885e…` (4 Qt) / `eee1e64b…` (7) / `5c363e68…` (39) |
| prior_report_sha / MD / JSON | `3da72489865ab4ecbd6f65a69eddac4c47206481` / `a43796373ea0d17738719238ea2d5e80396db0a9af9644c93d0d2ca3e114e84d` / `b35111f6c1d170e47fc69b6cb6316098209af74f8649e2932cd2801131cdd6de` |
| Время | `started_at_utc=2026-12-29T19:06:00Z`, VM `19:11:02–19:24:15Z`, `finished_at_utc=2026-12-29T19:26:45Z` |

## Привязка и входы

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `cbe58946…`; от цели
  `0←103`, от R2-основы `cf36f302…` — `0←43`. Кандидат меняет 7 файлов
  (`src/xgw/gui/listing.py`, `src/xgw/gui/pages.py`, `tests/test_gui_listing.py`,
  `tests/test_gui_qt.py`, `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/catalog.py`,
  `vpn_ui/xgw/sidebar.py`); относительно R2 диф включает также `src/xgw/watch/status.py`,
  `vpn_ui/xgw/backend.py`, `vpn_ui/xgw/overview.py` (прежние изменения P1/P2); все пины
  бандла, архивов, `files/gui/delta/names`, `shutdown.py` совпали.
- **Примечание к PIN:** в проверочном фрагменте карточки список `delta` ожидал 5 файлов и
  не включал `vpn_ui/xgw/backend.py` и `vpn_ui/xgw/overview.py`, хотя SHA-256 пина
  `eee1e64b…` соответствует фактическому 7-файльному дифу. Локально проверка `delta`
  выполнена с фактическим списком из 7 файлов; пины совпали. Существо привязки не изменено.
- **INPUTS=PASS:** 7 входов — `candidate.tar` `c1a30c1e…`, `parent.tar` `d7191e6a…`,
  `gui` `d0be885e…`, `delta` `eee1e64b…`, `names` `5c363e68…`, `prior.xml` `db350070…`
  (прежний DASHBOARD 104/104), `sources.sha256` `4ee27c36…`.
- **IMAGE=PASS:** принятый образ Qt `56c6af44…`; новый оверлей и instance-id; после прогона
  `qemu-img check` — без ошибок; исходный образ не изменён.

## DIRECTORY (визуальная сверка открытого окна R2)

- Открытое окно XGW доступно; просмотрены «Подписки» → управление подписками без открытия
  редактора, без ввода данных и без изменения настроек; возврат на карту выполнен.
- **Активные подписки: 2** — две карточки подписок, обе с ненулевым каталогом; вторая
  активная карточка присутствует. **Убранные: 1** — запись из config.toml в разделе
  «Убранные подписки из config.toml» с кнопкой возврата. **Одиночных ссылок нет** (все
  видимые записи — подписки). **Ошибок обновления нет; нулевого каталога нет.**
- В основном списке источников при этом виден один раздел подписки; расхождение «одна из
  двух» относится к основному списку, тогда как управление подписками показывает две
  активные карточки. `DIRECTORY=TWO_CONFIGURED` (2 активных; дополнительно 1 убранная
  запись из config.toml). Имена, ссылки, адреса и снимки не публикуются и не сохранялись.

## PACKAGES = PASS; BASELINE = PASS (7 ожидаемых отказов)

- **PACKAGES=PASS:** `OFFLINE_GUEST=PASS`, `PACKAGES=PASS`; хеш окружения
  `cac36309…` совпадает с принятым стендом (`environment.txt` идентичен), расхождений нет;
  Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2, ядро 6.8.0-155.
- **BASELINE:** родительское дерево с тремя перенесёнными тестовыми файлами; **7 failed,
  0 passed**; `RC=1`. Все отказы — новые проверки, ожидаемо отсутствующие в родителе:
  - `test_subscription_visibility_keeps_configured_sources[empty,no_reply,mobile,shared,error]`
    — `ValueError: not enough values to unpack (expected 2, got 1)`: старый расчёт не
    возвращает раздельно настроенные подписки и скрытые/пустые источники;
  - `test_builtin_keeps_empty_subscription_until_hidden` — `KeyError: 'backup'`:
    у родителя нет сохранения пустой подписки до её скрытия;
  - `test_subscription_directory_distinguishes_mobile_only_from_hidden` —
    `AttributeError: 'Sidebar' object has no attribute 'source_title'`: у родителя нет
    отдельного заголовка/счётчика подписок.
  Ошибок импорта, фикстур, окружения или Qt нет; это расхождения функциональности, а не
  стенда.

## Результаты кандидата

| Фаза | Результат | Время | Примечание |
| --- | --- | --- | --- |
| TARGET | **7/7 PASS** | 18,77 с | все 7 новых сценариев |
| LISTING | **13/13 PASS** | 8,10 с | список, пустые/скрытые подписки, ручные ссылки, пул, возврат |
| BUILTIN | **3/3 PASS** | 9,96 с | встроенный Qt, мобильная группа, подписи |
| ACCESS | **2/2 PASS** | 7,71 с | скрытие мёртвых/устаревших, счётчик свежих ответов |
| DASHBOARD | **105/105 PASS** | 304,04 с | карточка, текущий тег, история, каталог подписок |
| SIDEBAR | **44/44 PASS** | 40,35 с | боковой список, счётчики и подписи |
| WINDOW | **8/9 — BLOCKED** | 49,90 с | 1 отказ: регистр текста пустого источника |
| MAP | **1/1 PASS** | 7,54 с | карта и страна подтверждённого сервера |
| X11 | **16/16 PASS** | 50,89 с | 7 новых TARGET + 9 сценариев предыдущего задания |
| BASELINE | **7 failed** (ожидаемо) | 29,71 с | `RC=1`, причины выше |
| PRIOR_XML | **104/104 PASS** (отдельно) | — | `prior == DASHBOARD − TARGET`; `contract-check` до этой проверки не дошёл |

- **Уникальные идентификаторы:** 177 (`DASHBOARD 105 + SIDEBAR 44 + WINDOW 9 + MAP 1 +
  LISTING 13 + BUILTIN 3 + ACCESS 2`); TARGET ⊂ DASHBOARD/LISTING; X11 (16) ⊂ объединения;
  пропусков нет. Проверено отдельным разбором XML, поскольку штатный `contract-check`
  остановился на WINDOW.
- **WINDOW, первый отказ:**
  `tests/test_vpn_ui_window.py::test_sidebar_source_note_reserves_wrapped_height`:
  `assert note.text() == "Серверов нет"`, фактически `"серверов нет"`.
- **Причина:** кандидат намеренно сохраняет настроенную подписку без серверов в списке и
  формирует для неё счётчик `"серверов нет"` (нижний регистр) в `src/xgw/gui/listing.py`
  (`groups`), тогда как прежний WINDOW-тест ожидает заглавное `"Серверов нет"` из
  резервного текста. Это регрессия регистра в существующем сценарии; для исправления нужно
  либо сохранить `"Серверов нет"` для пустой настроенной подписки, либо согласованно
  обновить существующий тест; после этого повторить WINDOW и `contract-check`.
  Функционально пустой источник теперь не исчезает — что и требуется заданием, — но
  текстовый контракт WINDOW нарушен.
- **Доступность названий и счётчика в узком окне:** проверки высот/переноса в этом тесте
  дошли до текстовой проверки; на ней и остановились из-за регистра, поэтому итоговая
  доступность подписи пустого источника в узком окне не подтверждена. Остальные проверки
  SIDEBAR/WINDOW (включая ширины 200/280 px и подписи действий) прошли.

## Изоляция и SHUTDOWN

- KVM, 4 vCPU, 4096 МБ, `-nic none`, входной диск ro (`ro,relatime`), отдельный диск
  результатов, без общих каталогов; сеть в госте отсутствует, новый instance-id; тесты в
  одном сеансе обычного пользователя; `--prepare-offline-guest` только внутри офлайн-гостя.
- Гость выключен штатно: `QEMU_RC=0`, `SHUTDOWN=PASS` (`guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` без
  ошибок; принятый образ не изменён. Серийный журнал и результаты сохранены приватно.

## Вывод

`PIN=PASS` (с исправлением ошибочного списка `delta` в проверке), `TARGET_HEADS=MATCH`,
`INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`, `BASELINE=PASS` (7 ожидаемых отказов),
`TARGET=PASS` 7/7, `LISTING=PASS` 13/13, `BUILTIN=PASS` 3/3, `ACCESS=PASS` 2/2,
`DASHBOARD=PASS` 105/105, `SIDEBAR=PASS` 44/44, **`WINDOW=BLOCKED` 8/9**,
`MAP=PASS` 1/1, `X11=PASS` 16/16, `PRIOR_XML=PASS` 104/104 (отдельно),
`SHUTDOWN=PASS`, **`OVERALL=BLOCKED`**. `DIRECTORY=TWO_CONFIGURED`: 2 активные подписки,
1 убранная запись из config.toml, без ошибок обновления, нулевого каталога и одиночных
ссылок. Для продолжения нужно устранить расхождение регистра `«Серверов нет»` /
`«серверов нет»` в WINDOW и повторить проверки; живая приёмка и установка R3 остаются
открытыми. `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / серийный журнал | `6bffd889…` / `6bf41441…` / `02b1cd1f…` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `555ac715…` / `b766c513…` |
| `environment.txt` / `PACKAGES.log` | `cac36309…` / `4079db5b…` |
| `TARGET.xml` / `LISTING.xml` / `BUILTIN.xml` / `ACCESS.xml` | `a6cec400…` / `85aa63a4…` / `8eccaa99…` / `4b09f21f…` |
| `DASHBOARD.xml` / `SIDEBAR.xml` / `WINDOW.xml` / `MAP.xml` / `X11.xml` | `f57080b5…` / `ba44a0d4…` / `42b99210…` / `e2023b1f…` / `10e60894…` |
| `BASELINE.xml` / `steps.log` / `contract-check.log` | `f0acc687…` / `3f5c2a32…` / `ab8d6f65…` |
| `sources.sha256` | `4ee27c36…` |
