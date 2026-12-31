# ThinkCentre · P2 · Две подписки при смене состава серверов в Qt R5 (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM: **CONTROL** на R4 — **18 ожидаемых отказов**
`AttributeError: 'Sidebar' object has no attribute 'other_subscription'` (ключи совпали с
новыми 18); **PARENT** — 12 прежних случаев панели; **PANEL_STATE 30/30**, **DASHBOARD
136/136**, **X11 60/60**; `PANEL_SWITCH=PASS CASES=18 PER_BACKEND=18 CONTROL=18`,
`PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12`, `POPUP=PASS MOUSE=4 KEYBOARD=4 X11=8`,
`RETRY=PASS PHASE=DASHBOARD/X11 CHOICES=8 CANCELLED=6 REPEATED=6`,
**`CONTRACT=PASS DASHBOARD=136 PANEL_STATE=30 X11=60 UNIQUE=166`**. Прежние ключи:
**PRIOR_DASHBOARD 136/136**, **PRIOR_X11 42/42** (60−18), **PRIOR_PANEL_STATE 12/12**
(30−18); свойства popup совпали с прежним отчётом Qt. `DELTA_R4` 766/1; `PREFIX=PASS` для
`r4`/`parent-r5`/`r5`; модули до/после совпали, `parent-r5 == r5`, `r4` отличается только
sidebar. `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз не затронут;
0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-r5-mobile-mix-2026-12-31-64192ac2` |
| task_sha / task_sha256 | `13a4f73ceefaf56bc38ab9151f434ba0bd58cbb0` / `2f51574ced92505807a5e60221ab9304a3e9c7e8c3929b144bfd98a7b1414ccf` |
| candidate / candidate_sha | `64192ac2ea8c403872dfead09a3b854fb23ca4f9` / `64192ac2ea8c403872dfead09a3b854fb23ca4f9` |
| parent | `580d2c91702bb183476f72d3f76bd6e6aa898004` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-mobile-mix-20261231` / `88cacdbe6d0853e97a53bb4ee7e365de5c897072ba5411a9a85ad57838a42fc4` |
| candidate_tar / parent_tar / files | `a4e7a90e…` / `88e81547…` / `c52e6480…` |
| dashboard / parent_dashboard / panel_py | `fbdf8067…` / `fbdf8067…` / `f9162652…` |
| pipeline / parent_pipeline | `b8bc31b9…` / `8248057b…` |
| driver / exporter | `abe6c420…` / `644126c0…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior report (MD/JSON) | `19b25cec7c9006b84f008d159ea03bbef4178eeb` / `6bb4e84e…` / `0d33bb0a…` |
| prior Qt report (MD/JSON) | `71aed928d0405fd816f6ff19c0916f2026f22dd8` / `bdf8085d…` / `073595b9…` |
| prior Qt XML DASHBOARD / X11 / PANEL_STATE | `bf1d2cb6…` / `dcf75210…` / `94b38bbc…` |
| ancestry.txt SHA-256 | `93a1b53f6486019131561c880c95b8ce486da66db8c4dcb8a3dfb0dd1bc47165` |
| Время | `started_at_utc=2026-12-31T09:52:30Z`, VM `09:53:31–10:15:36Z` (1325 с), гость `09:55:41–10:15:21Z`, `finished_at_utc=2026-12-31T10:22:03Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `64192ac2…`; от цели `0←133`, от R2-основы — `0←73`; бандл `88cacdbe…` проверен, один
  head, родитель подтверждён. Изменён только `tests/test_subscription_pipeline.py`
  (`8248057b…` → `b8bc31b9…`): добавлен `test_panel_switch_keeps_both_subscriptions`
  (3 состава × 3 варианта второй подписки × мышь/пробел = 18) и помощник `_panel_state(...,
  main_mobile=...)`; `test_vpn_ui_dashboard.py`, `test_panel.py`, поставка R5 не менялись.
- **ANCESTRY=PASS:** `import 68413ab0… 131 71`; `packed 580d2c91… 132 72`;
  `mobile 64192ac2… 133 73` (SHA-256 `93a1b53f…`).
- **INPUTS=PASS:** `sources.sha256` — **12 строк**, всего файлов с ним **13**; SHA-256
  `855da7877232bcdb8a7dceeb3b09c2fd45797602848b4a53a820ca4d8e3deea3`. Входы:
  `candidate.tar` `a4e7a90e…`, `parent.tar` `88e81547…`, `candidate.tar.gz` `d2024c2c…`,
  `candidate.sha256` `6cb70bbf…`, `reference.tar.gz` `d26f2038…`, `reference.sha256`
  `cc11330e…1599`, `delta`, `delta4`, `names`, `prior-DASHBOARD.xml` `bf1d2cb6…`,
  `prior-X11.xml` `dcf75210…`, `prior-PANEL_STATE.xml` `94b38bbc…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (R4) | **18 failed** (71,47 с): все `AttributeError: 'Sidebar' object has no attribute 'other_subscription'`; ключи = 18 новых | 1 |
| PARENT (R5, родитель) | **12 passed** (97,48 с) | 0 |
| PANEL_STATE (R5, кандидат) | **30 passed** (176,71 с): 12 прежних + 18 новых | 0 |
| DASHBOARD | **136 passed** (307,28 с) | 0 |
| X11 | **60 passed** (314,45 с): 42 прежних + 18 новых | 0 |

- `steps.log`: `CONTROL RC=1`, `PARENT RC=0`, `PANEL_STATE RC=0`, `DASHBOARD RC=0`,
  `X11 RC=0`; `IMPORTS=PREFIX` во всех фазах. В CONTROL 18 failure-записей, все с
  `AttributeError` и `other_subscription`; `CONTROL.keys()==mix`; в логах PANEL_STATE/X11 нет
  `_click_second_subscription`.
- **PARENT 12** = прежние 12 случаев панели; **PANEL_STATE 30** = 12 прежних + 18
  `test_panel_switch_keeps_both_subscriptions`; **X11 60** = 12 PANEL_STATE + 10 старых +
  12 PRESS + 8 POPUP + 18 mix.

## PANEL_SWITCH: две подписки при 0 / 110 / 125 мобильных строках (18/18 × 2 backend)

| Мобильных в 1-й | 2-я подписка | VPN (обычные) | Мобильные строки | Видимые строки [старт, после переключения, после обновления, возврат] | Смена источника | Итог |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | `live` | `[125, 1]` | 0 | `[15, 1, 0, 15]` | `[1, 0]` | `sub:main` |
| 0 | `mobile` | `[125, 0]` | 1 | `[15, 0, 1, 15]` | `[1, 0]` | `sub:main` |
| 0 | `withdrawn` | `[125, 0]` | 0 | `[15, 0, 1, 15]` | `[1, 0]` | `sub:main` |
| 110 | `live` | `[15, 1]` | 110 | `[15, 1, 0, 15]` | `[1, 0]` | `sub:main` |
| 110 | `mobile` | `[15, 0]` | 111 | `[15, 0, 1, 15]` | `[1, 0]` | `sub:main` |
| 110 | `withdrawn` | `[15, 0]` | 110 | `[15, 0, 1, 15]` | `[1, 0]` | `sub:main` |
| 125 | `live` | `[0, 1]` | 125 | `[0, 1, 0, 0]` | `[1, 0]` | `sub:main` |
| 125 | `mobile` | `[0, 0]` | 126 | `[0, 0, 1, 0]` | `[1, 0]` | `sub:main` |
| 125 | `withdrawn` | `[0, 0]` | 125 | `[0, 0, 1, 0]` | `[1, 0]` | `sub:main` |

- В каждом составе проверены **мышь и пробел** (9 составов × 2 = 18 ключей на backend);
  значения для PANEL_STATE и X11 идентичны, все 18 пар совпали. `visible` — число видимых
  строк при первом показе, после переключения на вторую подписку, после обновления и при
  возврате к первой; `changes=[1,0]` — переход main → backup → main; итоговый источник
  `sub:main`.
- **Первая подписка:** при 0/110/125 мобильных строках обычных серверов `125/15/0`; видимых
  строк при старте `min(normal,15)` = 15/15/0; при 125 мобильных — «обычных серверов нет»,
  а мобильная группа содержит 125 строк.
- **Вторая подписка:** `live` — 1 живая строка (из запаса ядра); `mobile` — только
  мобильная строка (`mobile` = main_mobile + 1, строка помечена мобильной и заблокирована);
  `withdrawn` — последняя запись удалена из полного каталога, но запасной остаётся в снимке
  ядра: строка исчезает из обоих фильтров, подписка остаётся в выборе, `mobile` = main_mobile.
- **Переключение без открытия списка:** в обоих направлениях (кнопка 2/2 → backup, затем
  1/2 → main) выбор срабатывает мышью и пробелом; поиск очищается, фильтр остаётся
  `responding`; после обновления выбранный источник сохраняется, список перестраивается
  (`visible` после обновления 0 для live, 1 для mobile/withdrawn), затем возврат к первой
  подписке восстанавливает `15/15/0` видимых строк.
- **Мобильные строки:** счётчик = `main_mobile + (reply=="mobile")`; все они
  не `responding`/не `choosable`; при отсутствии обычных строк выбор заблокирован; 0 POST.

## POPUP/RETRY и PRESS

| Ситуация | Способ | popup_choice | popup_retry |
| --- | --- | --- | --- |
| `details` | mouse | `{"activated": ["sub:backup"], "filter": 1, "index": 1, "row": 1, "search": "", "source": "sub:backup", "visible": false}` | — |
| `details` | keyboard | `{"activated": ["sub:backup"], "filter": 1, "index": 1, "row": 1, "search": "", "source": "sub:backup", "visible": false}` | — |
| `reorder` | mouse | `{"activated": [], "filter": 1, "index": 1, "row": 1, "search": "NL", "source": "sub:primary", "visible": true}` | `{"activated": ["sub:backup"], "filter": 1, "index": 0, "row": 0, "search": "", "source": "sub:backup", "visible": false}` |
| `reorder` | keyboard | `{"activated": [], "filter": 1, "index": 1, "row": 1, "search": "NL", "source": "sub:primary", "visible": true}` | `{"activated": ["sub:backup"], "filter": 1, "index": 0, "row": 0, "search": "", "source": "sub:backup", "visible": false}` |
| `replacement` | mouse | `{"activated": [], "filter": 1, "index": 0, "row": 0, "search": "NL", "source": "sub:primary", "visible": true}` | `{"activated": ["sub:new"], "filter": 1, "index": 1, "row": 1, "search": "", "source": "sub:new", "visible": false}` |
| `replacement` | keyboard | `{"activated": [], "filter": 1, "index": 0, "row": 0, "search": "NL", "source": "sub:primary", "visible": true}` | `{"activated": ["sub:new"], "filter": 1, "index": 1, "row": 1, "search": "", "source": "sub:new", "visible": false}` |
| `hidden` | mouse | `{"activated": [], "filter": 1, "index": 0, "row": 0, "search": "NL", "source": "sub:primary", "visible": true}` | `{"activated": ["sub:backup"], "filter": 1, "index": 1, "row": 1, "search": "", "source": "sub:backup", "visible": false}` |
| `hidden` | keyboard | `{"activated": [], "filter": 1, "index": 0, "row": 0, "search": "NL", "source": "sub:primary", "visible": true}` | `{"activated": ["sub:backup"], "filter": 1, "index": 1, "row": 1, "search": "", "source": "sub:backup", "visible": false}` |

- В каждом режиме 8 `popup_choice`, 6 отмен (`reorder`, `replacement`, `hidden` × 2),
  6 успешных `popup_retry`; свойства совпали с прежним отчётом Qt и прежними XML.
  12 сценариев кнопки (6×2) прошли в DASHBOARD и X11; 0 POST.

## Архивы, модули, локальные поправки и SHUTDOWN

- **DELTA_R4=PASS** 766/1; **PREFIX=PASS** для `r4`, `parent-r5`, `r5`: `MANIFEST=MATCH
  FILES=636`, `IMPORTS=PREFIX`; списки девяти модулей до/после совпали: `r4`
  `bdfd38e5…`, `parent-r5` и `r5` `d93e21dd…`; `parent-r5 == r5`; `r4` отличается только
  `sidebar.py` (`9714079c…` → `a835b2d5…`).
- **Локальные поправки/первое отклонение:** отсутствуют — A, B, C, D выполнены как в
  карточке; `first_failure=null`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1325`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5MIX_INNER_RC=0`,
  `R5MIX_END_UTC=10:15:21Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы и неизвестное по R2:** только офлайн-VM, синтетические каталоги тестовой
  фикстуры. Рабочий шлюз остаётся на R2 с одной подпиской; реальные 125 серверов, мобильные
  строки или вторая подписка на R2 не создавались и не проверялись — выводы относятся к
  стенду R5. `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
  `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
  `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
  `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML,
  журналы и пути не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (131/71, 132/72, 133/73),
`INPUTS=PASS` (12 строк, 13 файлов), `ENVIRONMENT=PASS`, `DELTA_R4=PASS`, `PREFIX=PASS`,
`CONTROL=PASS` (18/18 ожидаемых `AttributeError`), `PARENT=PASS` 12/12,
`PANEL_STATE=PASS` 30/30, `DASHBOARD=PASS` 136/136, `X11=PASS` 60/60, `PRESS=PASS` (6+6),
`POPUP=PASS` (4+4), `RETRY=PASS` (6+6), `PANEL_SWITCH=PASS` (18 на backend, 18 CONTROL),
`PRIOR_DASHBOARD=PASS` 136/136, `PRIOR_X11=PASS` 42/42, `PRIOR_PANEL_STATE=PASS` 12/12,
`CONTRACT=PASS` (`UNIQUE=166`), `SHUTDOWN=PASS`, **`OVERALL=PASS`**. На синтетических
каталогах R5 подтверждено: при 125/15/0 обычных серверах (0/110/125 мобильных) Qt показывает
обе подписки, вторая доступна для переключения без открытия списка, мобильная группа
считается отдельно и заблокирована, удалённая из каталога запись исчезает, но подписка
сохраняется; после обновления выбор сохраняется, возврат к первой подписке работает; 0 POST.
Установка R5 на рабочий шлюз требует отдельного решения владельца, новой строгой проверки
и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b` |
| `prior-DASHBOARD.xml` | `bf1d2cb6c5854cb528440657e6c8d2c87c33b61b285d2b79a4ae53d316fd43da` |
| `prior-PANEL_STATE.xml` | `94b38bbc8ee5d4ab0f5ab645d38543ca64fe0768c643032a190669dde6183567` |
| `prior-X11.xml` | `dcf75210c8817e917bb12998880c01f413963cbc0854ea21aec67c4be4bb62b2` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 23 выхода и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `3253e1e2135342f3b76e8e1ec355f0862089c4e442e36945aea1491ffadb1c2d` |
| `CONTROL.xml` | `b50dabbf1ee9794abf9cae4bcc7f7ec8e28b48e8c5f35c8237912c4590f42805` |
| `DASHBOARD.log` | `a73829383ffaa48a8cce429408ed167326b09edcec1b34fb005250c6b0238bc3` |
| `DASHBOARD.xml` | `e7ca80d52e90e4ece06cfe22bd69d1b6ea83597caf91af9968e7a1b7d559a310` |
| `PANEL_STATE.log` | `dcb88ecff51b27b3a35450babe9d5dcb9d4ee3e2fc8fe4ad84afe337a1f7facb` |
| `PANEL_STATE.xml` | `0e715672675aef5507abbdf464581995f54241cd1b60d170972bb38e5b098e3a` |
| `PARENT.log` | `55bb9c4632c82b09a6c62cceacd7485243e3a9cbea9258025015aa5c645b0ac8` |
| `PARENT.xml` | `318d5199a8d1c471d6bcb3ad842c85de1f73f29514a82808aa88cb8e503f7992` |
| `X11.log` | `e813878b82b9df5e15dcdcd1030903b556509b98f10bf9e6d80b455b3659c4b0` |
| `X11.xml` | `508a87d2b91dbdc37321b0df3d3cfedc91af55b63ba510d1e6a169755cba3ec9` |
| `contract-check.log` | `de55e2e628fb6a054f2a4416f51b09fb448df3c46eebc18775365250868c8051` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `parent-r5-modules-after.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `parent-r5-modules-before.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `parent-r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `r4-modules-after.sha256` | `bdfd38e5c4dc6a7dce793f60e0e90bc580e5d73a33a96902e22a219453b82797` |
| `r4-modules-before.sha256` | `bdfd38e5c4dc6a7dce793f60e0e90bc580e5d73a33a96902e22a219453b82797` |
| `r4-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `r5-modules-after.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `r5-modules-before.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `steps.log` | `8ca86737948792af8a05625a6f98a0e3fddfa6d8266833d4f660e5552e389477` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `855da7877232bcdb8a7dceeb3b09c2fd45797602848b4a53a820ca4d8e3deea3` / `93a1b53f6486019131561c880c95b8ce486da66db8c4dcb8a3dfb0dd1bc47165` |
| `A.log` / `B.log` / `vm-serial.log` | `26aa51cb9ae1d95bc319c90f45538684a0fd7b6835e350d30c4f936332d3e26b` / `04c7b6551829641c5afbae4980ff92b4af40b9c6ee7ecc67615c8113556602b0` / `39cbc3ac36f6691a10dfa30116ed52a888c339f4bdcf66b7adb3173d29d7b396` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `ab4148130e39a4ec578466a90dad63bbec670d28661b212b702960f6982b501c` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `189565062f03fd03fcca197e484cb621d1b3fb4dda290d3ed83dc061892215e4` |
| `test_subscription_pipeline.py` кандидат / родитель | `b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13` / `8248057b6bf76055c1c4c48703e4c189d1f75717ec575ed7799e90bfc697b8ce` |
| `test_vpn_ui_dashboard.py` / `test_panel.py` | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` / `f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний отчёт MD / JSON (архив) | `6bb4e84e58b5cb0a0083f47774a571f2670911d79e815937b04917e141384922` / `0d33bb0a4c849abd29a40683731912c6f63209a6698cbe7eaa87a8b36eeb4eaf` |
| Прежний отчёт Qt MD / JSON | `bdf8085d07850a788d0354cc8aaaa050e57d3fff834e61fc2c0020beec21f79a` / `073595b90e0c679e4f53eecf7ec28f7133f66767d1535dbdb7b0c4e56f129b3e` |
