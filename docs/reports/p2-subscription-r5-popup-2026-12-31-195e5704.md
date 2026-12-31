# ThinkCentre · P2 · Выбор подписки в открытом списке при обновлении каталога (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM: **DASHBOARD 136/136** (328,78 с), **X11 42/42**
(204,30 с), **PANEL_STATE 12/12** (95,51 с), **CONTROL** на R4 — **12 ожидаемых отказов**
(35,32 с). В обоих режимах — **8 новых сценариев открытого списка** (4 ситуации ×
мышь/пробел) и **12 сценариев отдельной кнопки**; `POPUP=PASS MOUSE=4 KEYBOARD=4 X11=8`,
`PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12 CONTROL=12`, **`CONTRACT=PASS DASHBOARD=136
PANEL_STATE=12 X11=42 UNIQUE=148`**. Прежние ключи совпали: **PRIOR_DASHBOARD 128/128**
(136−8), **PRIOR_X11 34/34** (42−8), **PRIOR_PANEL_STATE 12/12**. `DELTA_R4` 766/1;
`PREFIX=PASS` для `r4`/`r5`, модули до/после совпали, `IMPORTS=PREFIX`. `SHUTDOWN=PASS`
(`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз не затронут, 0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-r5-popup-2026-12-31-195e5704` |
| task_sha / task_sha256 | `6a0381af0d416fbbc0c5636c7f6fb49875094ace` / `4e513c468ccb1ce263b01b2504d9eebb63c5ff37884a99c02b57377c62c104a3` |
| candidate / candidate_sha | `195e57042d0b0854621b6ef70abe3a60ce831642` / `195e57042d0b0854621b6ef70abe3a60ce831642` |
| parent | `68d8086216b5bf0b09a3b722775c17f8d34b81b3` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-popup-20261231` / `2af41bd7a2d4ef4997184231a5105b1e5a7eb875fe9219d78168d5eb472914b8` |
| candidate_tar / parent_tar / files | `51d87430…` / `107e158e…` / `8961e688…` |
| dashboard / parent_dashboard | `e9c057a8…` / `fc8c3ee2…` |
| pipeline / driver / exporter | `5b49c59c…` / `abe6c420…` / `644126c0…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior report (MD/JSON) | `b738dcc9fbe4b1272fc74368bea87a820a1e2cab` / `cc2b4c1c…` / `ebbe86ba…` |
| prior Qt XML DASHBOARD / X11 / PANEL_STATE | `f90ed277…` / `c44082fc…` / `62e7eb60…` |
| ancestry.txt SHA-256 | `a67bc9c4dee05e4b6ccda7b4fa02b9934aacadb987a3248647bf3a4407c077aa` |
| Время | `started_at_utc=2026-12-31T05:02:30Z`, VM `05:03:30–05:20:00Z` (990 с), гость `05:06:11–05:19:46Z`, `finished_at_utc=2026-12-31T05:23:41Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `195e5704…`; от цели `0←129`, от R2-основы — `0←69`; бандл `2af41bd7…` проверен, один
  head, родитель подтверждён. Изменён только `tests/test_vpn_ui_dashboard.py`
  (`fc8c3ee2…` → `e9c057a8…`): добавлен `test_subscription_popup_refresh_during_choice`
  (4 ситуации × 2 способа) и сохранён прежний тест кнопки; код поставки R5 не менялся
  (`delta` 7, `delta4` 1, `names` 39).
- **ANCESTRY=PASS:** `press dc1b703c… 127 67`; `fix 68d80862… 128 68`;
  `popup 195e5704… 129 69` (SHA-256 `a67bc9c4…`).
- **INPUTS=PASS (15):** `candidate.tar` `51d87430…`, `parent.tar` `107e158e…`,
  `candidate.tar.gz` `d2024c2c…`, `candidate.sha256` `6cb70bbf…`, `reference.tar.gz`
  `d26f2038…`, `reference.sha256` `cc11330e…1599`, `delta`, `delta4`, `names`,
  `prior-DASHBOARD.xml` `f90ed277…`, `prior-X11.xml` `c44082fc…`,
  `prior-PANEL_STATE.xml` `62e7eb60…`, `sources.sha256`
  `adf264a4ee6f09e16516b9996dc1d12d59f924c5707951b4cac7c540477e1c89`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (R4) | **12 failed** (35,32 с): все `missing second subscription button`; ожидаемо | 1 |
| PANEL_STATE | **12 passed** (95,51 с) | 0 |
| DASHBOARD | **136 passed** (328,78 с) | 0 |
| X11 | **42 passed** (204,30 с) | 0 |

- `steps.log`: `CONTROL RC=1`, `PANEL_STATE RC=0`, `DASHBOARD RC=0`, `X11 RC=0`;
  `IMPORTS=PREFIX` во всех фазах; `C_RC=0`; `NON_PASS` пуст для всех прошедших фаз.
- **PRIOR:** `DASHBOARD 128/128` = 136 − 8 новых popup; `X11 34/34` = 42 − 8;
  `PANEL_STATE 12/12` — полное совпадение; все прежние случаи passed; 10 старых X11-случаев
  вне PANEL_STATE и новых групп на месте.
- **Eight popup keys:** `details`, `reorder`, `replacement`, `hidden` × `mouse`, `keyboard`;
  **12 press keys** (`details`, `reorder`, `replacement`, `hidden`, `third`, `manual` × 2)
  сохранены; `CONTROL` = ровно 12 press-ключей.

## POPUP: открытый список, 4 ситуации × мышь/пробел (8/8)

| Сценарий | Мышь | Пробел | activated | Popup после | picker | Поиск | row/idx | Примечание |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `details` | PASS | PASS | ["sub:backup"] | закрылся | sub:backup | "" | 1/1 | выбор второй подписки подтверждён; поиск очищен |
| `reorder` | PASS | PASS | [] (отмена) | остался открыт | sub:primary | "NL" | 1/1 | ожидаемая отмена при перестройке списка; backup остаётся в списке |
| `replacement` | PASS | PASS | [] (отмена) | остался открыт | sub:primary | "NL" | 0/0 | замена backup → new; выбор отменён, new не активирован |
| `hidden` | PASS | PASS | [] (отмена) | остался открыт | sub:primary | "NL" | 0/0 | backup скрыт; выбор отменён, ничего не активировано |

- **Обновление сведений (`details`):** после обновления открытый список остаётся, отпускание
  мыши / Enter активирует **исходную цель** `sub:backup`: `activated=["sub:backup"]`, popup
  закрывается, `picker=sub:backup`, поиск очищен, строка и индекс совпадают (1/1). Оба
  способа.
- **Перестановка (`reorder`):** список перестраивается; допустимы сохранение цели по id или
  отмена. Фактически — **отмена**: `activated=[]`, popup остаётся видимым, `picker` остаётся
  `sub:primary`, поиск `NL` сохранён, `backup` остаётся в списке (строка 1/1). Никакой
  чужой подписки не активировано.
- **Замена (`replacement`):** `backup` заменён на `new`; `activated=[]`, выбор отменён,
  `picker=sub:primary`, поиск `NL` сохранён; `backup` отсутствует, `new` не активирован;
  строка 0/0.
- **Скрытие (`hidden`):** `backup` скрыт; `activated=[]`, выбор отменён, `picker=sub:primary`,
  поиск `NL` сохранён; строка 0/0; ничего не активировано.
- Во всех восьми случаях `activated` не содержит чужого источника, поиск и фильтр
  согласованы с итогом, `sources.currentRow()==picker.currentIndex()`, **0 POST**.
- **Сценарии кнопки (12):** `PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12` — прежнее поведение
  сохранено: `details/reorder` выбирают backup, `replacement` после нового щелчка — new,
  `hidden/third/manual` отменяют; прежний отчёт `b738dcc9…` принят на стенде.

## Архивы, префиксы и SHUTDOWN

- **DELTA_R4=PASS:** 766/1. **PREFIX=PASS:** `r4` (R4 `d26f2038…`), `r5` (R5 `d2024c2c…`);
  `MANIFEST=MATCH FILES=636`; модули до/после совпали: `r4` `56561630…`, `r5`
  `2a8c3c4d…`; различие `r4`/`r5` только в `sidebar.py` (`9714079c…` → `a835b2d5…`).
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=990`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5POP_INNER_RC=0`,
  `R5POP_END_UTC=05:19:46Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Локальные поправки/первое отклонение:** отсутствуют — A, B, C и D выполнены как в
  карточке; `first_failure=null`. Диагностика фактических `activated`/попапа для таблицы
  выполнена на хосте с тем же деревом кандидата (offscreen) и в фазы карточки не входит.
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб/nspawn/установки
  на шлюзе. Рабочий шлюз остаётся на R2: `DIRECTORY=NOT_RECHECKED`,
  `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
  `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
  `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
  `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (127/67, 128/68, 129/69),
`INPUTS=PASS`, `ENVIRONMENT=PASS`, `DELTA_R4=PASS`, `PREFIX=PASS`, `CONTROL=PASS` (12/12
ожидаемых отказов R4), `PANEL_STATE=PASS` 12/12, `DASHBOARD=PASS` 136/136, `X11=PASS`
42/42, `PRESS=PASS` (6+6), `POPUP=PASS` (4+4), `PRIOR_DASHBOARD=PASS` 128/128,
`PRIOR_X11=PASS` 34/34, `PRIOR_PANEL_STATE=PASS` 12/12, `CONTRACT=PASS` (`UNIQUE=148`),
`SHUTDOWN=PASS`, **`OVERALL=PASS`**. Ожидаемый выбор в открытом списке подтверждён при
обновлении сведений; перестановка отменяет начатый выбор без чужой активации; замена и
скрытие отменяют выбор; кнопка второй подписки работает как прежде. Установка R5 на рабочий
шлюз требует отдельного решения владельца, новой строгой проверки и свежей сверенной
копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `51d87430caa82208c717ea7a48b366cb5dea732e9b9aa474719ccbf6dbc98f59` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `107e158ed75bcbd9147b14c3929475c7aa1a322823423deb2d0e5c3e10785d41` |
| `prior-DASHBOARD.xml` | `f90ed277b1bbdd6ab1404e1472d7297860361b2d1f69fce3b8400655cd7b1ae8` |
| `prior-PANEL_STATE.xml` | `62e7eb604eaa4b8a07c4278feddd98594945fcf3205ae28f84b2088b63faf361` |
| `prior-X11.xml` | `c44082fc002b457dc1273dccc7821dd4633a03e634df193f44c27bc6bad66150` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 18 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `0c8beb3b234840261e4f8708391229843ac5b1e389388ec476cd91ed2ff8411e` |
| `CONTROL.xml` | `d211d50d24a455dfb337af87c96a0edd27f368293bd8388b35d0919e43a5140c` |
| `DASHBOARD.log` | `9371634ab537c48b8b45ea1d99b6f8603ef0a5f8dc1e3c0d195acff4b47a7f07` |
| `DASHBOARD.xml` | `59c0da841c37776ede559e5f39444e868f68f42ac2264c95373c637144fde426` |
| `PANEL_STATE.log` | `cdc4a7e58594b2fd5a390c6c6aba145d0dffff7dd84526de38fe9e1e2e147644` |
| `PANEL_STATE.xml` | `8dce81210042daa41b0ef9b2dea20ac0469e4b4c718d223998230b89eb63a24a` |
| `X11.log` | `f3c7f71c00dcf3183ee14944ce4630f87e3bd5a876dc48bb08574a08aa4ea19f` |
| `X11.xml` | `918649b9b579464911869ab46af8a181d781d1d20fd15aec8dfe716360211bed` |
| `contract-check.log` | `9159e39f99b55213f4493f95b5a6777e1b210361eca4cfb0da302fd073204bf0` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `r4-modules-after.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-modules-before.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `r5-modules-after.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-modules-before.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `steps.log` | `66c8e2f0e5910ab09870a2edfacd99f83d14953d7ae3807a3bf9a66c1e024ac0` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `adf264a4ee6f09e16516b9996dc1d12d59f924c5707951b4cac7c540477e1c89` / `a67bc9c4dee05e4b6ccda7b4fa02b9934aacadb987a3248647bf3a4407c077aa` |
| `A.log` / `B.log` / `vm-serial.log` | `e7aa53b0ab70614dfc9482b6cc26d8c91e840f9555eba3b6f7b3a5e665a6b647` / `7d51167ec85e039201480ad20a222bad4a1f485a70bbd737c1d961c9aacbdca7` / `d19ecfbba72d8eae24e46704fd95f79ff509bcf7b5ca6c514a9750855a726361` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `4287f78ef9c29f7e88debe4f29fce3b305492f2eb49b0270910925df7212b5a9` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `d7ed5c14e9c3af64675ae7faf7a87bfcf99a661643c1fd5ad3249b3e378bf9dd` |
| Новый / родительский `test_vpn_ui_dashboard.py` | `e9c057a857f62c20e7a7d8c07d9fb6e8b43dcedf2a3391f6acece00a6b0c177b` / `fc8c3ee271158f83fcd5aea1f9b11b43fbac26ccf2772b9945b577cb2c14ff77` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний отчёт MD / JSON | `cc2b4c1c5f6659d78963db8c3ec938f526300519b524a9b60225413971fb2634` / `ebbe86baeb13820858b50e1d0d4dc9a7bcef94216c32a9c7d5d2950d7f48f8b0` |
