# ThinkCentre · P2 · Обновление списка подписок между нажатием и отпусканием кнопки Qt (итог: BLOCKED — 6 из 12 новых случаев)

**Итог: BLOCKED.** В одноразовой офлайн-VM: **PANEL_STATE 12/12**, **CONTROL 12/12
ожидаемых отказов R4** (`missing second subscription button`), но **DASHBOARD 122/128** и
**X11 28/34** — по **6 падений** в обоих режимах, все в новом
`test_other_subscription_refresh_during_press`: `details` (mouse/keyboard), `reorder`
(mouse/keyboard) и `replacement` (mouse/keyboard). `hidden`, `third`, `manual` проходят в
обоих режимах. Причина — способ наблюдения в тесте, а не выбор подписки: `clicked` не несёт
аргумента, а лямбда теста читает `switch.source_id` **после** слота
`_select_other_subscription`, который выбирает цель и синхронно перестраивает кнопку на
другую подписку (`sub:primary`). Диагностика (хост, тот же кандидат, offscreen) показывает
корректный выбор: `details`/`reorder` → `picker=sub:backup`; `replacement` после отдельного
щелчка → `picker=sub:new`; при этом `clicks` содержит `['sub:primary']` вместо
`['sub:backup']`/`['sub:new']`. `CONTRACT` остановился на `steps.log`
(`contract-check.log` 0 Б); остальные структурные проверки выполнены вручную: 140
уникальных, приоры 116/22/12 совпали по ключам, `CONTROL` = 12 новых ключей. Архивы:
`DELTA_R4` 766/1, оба префикса `PREFIX=PASS`, `IMPORTS=PREFIX`; 0 POST. `SHUTDOWN=PASS`
(`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз не затронут.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-r5-press-2026-12-31-dc1b703c` |
| task_sha / task_sha256 | `ee8cb0b90fb6b30c8b6bad0a7747fde8151c8fde` / `136d1543faf49258ab94c735c86a6c637fc88d399f6e487a3989662932364c9b` |
| candidate / candidate_sha | `dc1b703cf8a4aa1e23ebd0799011615630eefac0` / `dc1b703cf8a4aa1e23ebd0799011615630eefac0` |
| parent | `5732051eb55abf13ee384f1b6a8ad763d9ce9c8e` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-press-20261231` / `a5a48505e23ef30b1d80fbf6e6df1bc84831cd0133d0ec0746373dc6efba0030` |
| candidate_tar / parent_tar / files | `a3d5e678…` / `55ce602c…` / `8961e688…` |
| dashboard / parent_dashboard / pipeline / driver | `4767be6c…` / `326c07a3…` / `5b49c59c…` / `abe6c420…` |
| exporter / delta / delta4 / names | `644126c0…` / `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior report (MD/JSON) | `d107958b8779ecd5f9c20ed35b5b2420b8aa24c1` / `81877b0f…` / `bd1685ce…` |
| ancestry.txt SHA-256 | `cc1f973b4aedf261fe150de2dd99206156be522ae34cb876f0428add12c7964e` |
| Время | `started_at_utc=2026-12-31T03:02:30Z`, VM `03:20:43–03:35:35Z` (892 с), гость `03:22:38–03:35:24Z`, `finished_at_utc=2026-12-31T03:39:02Z` |

## Привязка, ancestry и входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `dc1b703c…`; `code.bundle` `a5a48505…` проверен и совпал с Git; от цели `0←127`, от
  R2-основы — `0←67`. Изменён только `tests/test_vpn_ui_dashboard.py` (`4767be6c…`);
  `pipeline`, `driver`, `exporter` и поставка R5 не менялись; `delta` 7, `delta4` 1,
  `names` 39.
- **ANCESTRY=PASS:** `ancestry.txt` —
  `backup c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a 125 65`;
  `handoff 5732051eb55abf13ee384f1b6a8ad763d9ce9c8e 126 66`;
  `press dc1b703cf8a4aa1e23ebd0799011615630eefac0 127 67` (SHA-256 `cc1f973b…`).
  **Расхождение 62/65:** в сохранённом `A.log` предыдущего задания **нет** команды подсчёта
  коммитов для родителя — там проверялись только кандидатские `126/66`; следовательно,
  «62» в прошлом отчёте было ошибкой ручного текста, а не результатом команды. Фактически
  от R2-основы `cf36f302…` до `c2ad93b4` — **65** (от цели — 125), что и подтверждено
  текущим `ancestry.txt`; прежний отчёт не редактировался.
- **INPUTS=PASS (12):** `candidate.tar` `a3d5e678…`, `candidate.tar.gz` `d2024c2c…`,
  `candidate.sha256` `6cb70bbf…`, `delta`, `delta4`, `names`, `reference.tar.gz` `d26f2038…`,
  `reference.sha256` `cc11330e…1599`, `prior-DASHBOARD.xml` `20f1a159…`,
  `prior-X11.xml` `0daefa31…`, `prior-PANEL_STATE.xml` `80a4a6f6…`, `sources.sha256`
  `4267f8505e9fb5036be72d1a1714dec31c2549950890cdae9e3cfbecc6cf42cd`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (R4) | **12 failed** (31,36 с): все `missing second subscription button`; ожидаемо | 1 |
| PANEL_STATE | **12 passed** (94,66 с) | 0 |
| DASHBOARD | **6 failed, 122 passed** (290,90 с) | 1 |
| X11 | **6 failed, 28 passed** (182,79 с) | 1 |

- `steps.log`: `CONTROL RC=1`, `PANEL_STATE RC=0`, `DASHBOARD RC=1`, `X11 RC=1`;
  `IMPORTS=PREFIX` во всех фазах. `CONTRACT` остановился на проверке `steps.log`
  (`contract-check.log` 0 Б).
- **Падения (одинаково в DASHBOARD и X11):** `details-mouse`, `details-keyboard`,
  `reorder-mouse`, `reorder-keyboard` — строка 562 `assert clicks == ["sub:backup"]` →
  `['sub:primary']`; `replacement-mouse`, `replacement-keyboard` — строка 571
  `assert clicks == ["sub:new"] and picker.currentData() == "sub:new"` → `['sub:primary']`.
- **Проходят:** `hidden`, `third`, `manual` (оба режима).

## PRESS: шесть ситуаций × мышь/пробел (12 случаев)

| Ситуация | Мышь | Пробел | Выбор после отпускания (диагностика) | clicked |
| --- | --- | --- | --- | --- |
| `details` | FAIL, строка 562 | FAIL, строка 562 | `sub:backup` | 1 сигнал, записан `sub:primary` |
| `reorder` | FAIL, строка 562 | FAIL, строка 562 | `sub:backup` | 1 сигнал, записан `sub:primary` |
| `replacement` | FAIL, строка 571 | FAIL, строка 571 | при отпускании остаётся `sub:primary`; после отдельного щелчка — `sub:new` | 0 до нового щелчка; после — 1, записан `sub:primary` |
| `hidden` | PASS | PASS | `sub:primary` (нажатие отменено) | 0 |
| `third` | PASS | PASS | `sub:primary` (нажатие отменено) | 0 |
| `manual` | PASS | PASS | `sub:manual` (нажатие отменено) | 0 |

- **Разбор:** `_OtherSubscription.clicked` не передаёт источник; обработчик
  `_select_other_subscription` подключён раньше тестовой лямбды. Он берёт `source_id` цели и
  выбирает её, после чего `refresh()` меняет `source_id` кнопки на **другую** подписку
  (`sub:primary`). Лямбда теста фиксирует уже изменённое значение. Поэтому `details/reorder`
  выбирают `backup`, `replacement` после нового щелчка выбирает `new`, но `clicks` содержит
  `sub:primary`. Это дефект наблюдения в новом тесте (нужно фиксировать цель до обработчика
  или проверять `picker`/явный payload), а не выбора подписки; `hidden/third/manual`
  подтверждают отмену нажатия, 0 сигналов и 0 POST.
- **Структурные проверки (вручную, после остановки контракта):** `DASHBOARD` 128,
  `PANEL_STATE` 12, `X11` 34, уникальных **140** (`DASHBOARD ∪ PANEL_STATE`, X11 ⊆ 140,
  `X11 − PANEL_STATE = 22`); `CONTROL` = ровно 12 новых ключей, все failed; `PRIOR_DASHBOARD`
  116/116 = `DASHBOARD − press`, `PRIOR_X11` 22/22 = `X11 − press`, `PRIOR_PANEL_STATE` 12/12;
  все прежние случаи passed. Ожидаемый `PRESS=PASS MOUSE=6 KEYBOARD=6` не достигнут:
  проходит 3/6 в каждом режиме.

## Архивы, префиксы и SHUTDOWN

- **DELTA_R4=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`; **PREFIX=PASS** для `r4`
  (`d26f2038…`) и `r5` (`d2024c2c…`), `MANIFEST=MATCH FILES=636`; модули до/после совпали:
  `r4` `56561630…`, `r5` `2a8c3c4d…`; `IMPORTS=PREFIX`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=892`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5PRESS_INNER_RC=1`
  (из-за провала контракта), `R5PRESS_END_UTC=03:35:24Z`; `qemu-img check` без ошибок;
  образ-основа `56c6af44…` не изменён.
- **Локальные поправки:** в D локально перенесено сохранение артефактов и `SHA256SUMS` до
  проверки контракта, чтобы свидетельства провала сохранились; содержимое тестов,
  кандидата и ожиданий не менялось. Первый прогон воспроизвёл те же 6+6 падений; его
  `vm-serial-run1.log` сохранён. Диагностика выбора выполнена на хосте с тем же деревом
  кандидата (offscreen) и в фазы карточки не входит.
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб/nspawn/установки
  на шлюзе. Рабочий шлюз остаётся на R2: `DIRECTORY=NOT_RECHECKED`,
  `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
  `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
  `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
  `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (125/65, 126/66, 127/67),
`INPUTS=PASS`, `ENVIRONMENT=PASS`, `DELTA_R4=PASS`, `PREFIX=PASS`, `CONTROL=PASS` (12/12
ожидаемых отказов R4), `PANEL_STATE=PASS` 12/12, **`DASHBOARD=FAIL` 122/128**,
**`X11=FAIL` 28/34**, **`PRESS=FAIL` 6/12**, `PRIOR_DASHBOARD=PASS` 116/116,
`PRIOR_X11=PASS` 22/22, `PRIOR_PANEL_STATE=PASS` 12/12, **`CONTRACT=FAIL`**,
`SHUTDOWN=PASS`, **`OVERALL=BLOCKED`**. Выбор подписки при удержании нажатия и после
замены работает (диагностика), но новый тест фиксирует `clicked` уже после перестройки
кнопки и потому получает `sub:primary` вместо `sub:backup`/`sub:new`; для PASS нужно
исправить наблюдение в тесте (фиксировать цель до слота или проверять `picker`) либо
передавать источник в сигнале. Установка R5 на рабочий шлюз требует отдельного решения
владельца.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `a3d5e678223b078c59ae3d828e419d2f0645610300e07a27d7b1fb151388d4d2` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `prior-DASHBOARD.xml` | `20f1a159b927f882291e89fec50f89682b2a528ab7656566829b8d741fad2218` |
| `prior-PANEL_STATE.xml` | `80a4a6f6bf77fb5db8ce4f8fd4ff5da9c4556e59d4bc984859e2fd9621b17771` |
| `prior-X11.xml` | `0daefa3145e3017bb522414c1e48e936c1e3cecf1a9bc4b063ccd1297e983b51` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 18 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `3a2f72fe129fdb97b4e6364c003a02ef1f5523e5e2eda6d20b18c40e522d57b1` |
| `CONTROL.xml` | `a494b90aba7a796f0cb6154b0958c0492e74e34e45156dd70376f96cdc7ca92b` |
| `DASHBOARD.log` | `0944b4f10ec7946ad1dce66a5e1dc35d6a49836c883706f940f3ca82972561a4` |
| `DASHBOARD.xml` | `d52815a084e9e934335cee2becedbbb1c355351c0a3dad456c7601f46dd865c0` |
| `PANEL_STATE.log` | `a1d37beb7ee814d87cfa499408686bb45ad11482bb428ff1389be3c034444d1b` |
| `PANEL_STATE.xml` | `d154fb1c2add03d87e46e13e77eabd9c1904fd8d0dc815e57d4f482f51e5ba51` |
| `SHA256SUMS` | `8aa63cd45c576b47dd72c791ff88bed1e182738475e92c0b1f365cbebf5f7428` |
| `X11.log` | `0dfde2611b1e50681a141107f8e29a3ea81eb7eba623fa229a3c46b10989d0c0` |
| `X11.xml` | `a610697c431816b475e36193521b4e83327833889f9633a5c979e3b709c47e9e` |
| `contract-check.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `r4-modules-after.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-modules-before.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `r5-modules-after.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-modules-before.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `steps.log` | `0bfc9c0df87c0559c1b098c22d1820b705787256e4035fd0f6693e7ebc7afb86` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `4267f8505e9fb5036be72d1a1714dec31c2549950890cdae9e3cfbecc6cf42cd` / `cc1f973b4aedf261fe150de2dd99206156be522ae34cb876f0428add12c7964e` |
| `A.log` / `B.log` / `vm-serial.log` | `b2a2348126360970c28f1c2297d8f60e0f5f5982a6db8ae583258df68ff2c653` / `37b050bdf22b63d9f02d06eb002de731b00e602dfd5ca63fc0a29f529d7227e1` / `f572a638eb40ee5bf9a532a6de5bad6fb0e0780e75e9c134fe372954f93a154a` |
| `vm-serial-run1.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `2cb05af6475dfc2402b04c1b099d880dc73e3c4e9cfc1a876264260ebcca237e` / `383e7cf76ea529756b3d6eb81a637a6331cee9c006a648394ce7bcbe56593d26` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний `DASHBOARD.xml` / `X11.xml` / `PANEL_STATE.xml` | `20f1a159b927f882291e89fec50f89682b2a528ab7656566829b8d741fad2218` / `0daefa3145e3017bb522414c1e48e936c1e3cecf1a9bc4b063ccd1297e983b51` / `80a4a6f6bf77fb5db8ce4f8fd4ff5da9c4556e59d4bc984859e2fd9621b17771` |
