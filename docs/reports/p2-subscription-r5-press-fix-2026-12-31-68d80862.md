# ThinkCentre · P2 · Проверка выбора подписки при обновлении Qt во время нажатия (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM на **двух временных установках одного архива R5**
сравнены старый и исправленный тест: **REPLAY 6 failed / 6 passed** и **REPLAY_X11 6 failed /
6 passed** (те же шесть ключей `details`, `reorder`, `replacement` × мышь/пробел; строки
562 и 571), **CONTROL** на R4 — **12 ожидаемых отказов** `missing second subscription
button`. Исправленный тест на R5: **DASHBOARD 128/128, PANEL_STATE 12/12, X11 34/34**,
`PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12 CONTROL=12`, **CONTRACT=PASS DASHBOARD=128
PANEL_STATE=12 X11=34 UNIQUE=140**, `BLOCKED_DASHBOARD=MATCH KEYS=128 REPAIRED=6`,
`BLOCKED_X11=MATCH KEYS=34 REPAIRED=6`; приоры `116/22/12` совпали по ключам. `DELTA_R4`
766/1; три префикса (`r4`, `original`, `r5`) — `PREFIX=PASS`, модули до/после совпали,
`original == r5`, `IMPORTS=PREFIX`. `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа не изменён;
рабочий шлюз не затрагивался, 0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-r5-press-fix-2026-12-31-68d80862` |
| task_sha / task_sha256 | `2c09333237d8cae1668b151e673abcab80120925` / `c116ff10eee291e1389fbcfcbc4f1eea8c79e8bf016b103de76011ba2ab187bd` |
| candidate / candidate_sha | `68d8086216b5bf0b09a3b722775c17f8d34b81b3` / `68d8086216b5bf0b09a3b722775c17f8d34b81b3` |
| parent | `dc1b703cf8a4aa1e23ebd0799011615630eefac0` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-press-fix-20261231` / `aa30a08856d73b36ce539305f9376e462b86aeb8d2d155850c7af04b4ede9c53` |
| candidate_tar / parent_tar / files | `107e158e…` / `a3d5e678…` / `8961e688…` |
| dashboard / parent_dashboard | `fc8c3ee2…` / `4767be6c…` |
| pipeline / driver / exporter | `5b49c59c…` / `abe6c420…` / `644126c0…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior report (MD/JSON) | `59bf5b0cf8933b97b5694ff4d59c3f31cdc2bae7` / `c038216b…` / `3488c08a…` |
| blocked XML DASHBOARD / X11 | `d52815a0…` / `a610697c…` |
| prior Qt XML DASHBOARD / X11 / PANEL_STATE | `20f1a159…` / `0daefa31…` / `80a4a6f6…` |
| ancestry.txt SHA-256 | `1bc94cce473661d0131d68c67fac8671a1255c4f30af75fd004bca33a4dbafd9` |
| Время | `started_at_utc=2026-12-31T03:52:30Z`, VM `04:19:41–04:37:00Z` (1039 с), гость `04:21:48–04:36:46Z`, `finished_at_utc=2026-12-31T04:41:46Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `68d80862…`; от цели `0←128`, от R2-основы — `0←68`; бандл `aa30a088…` проверен, один
  head, родитель подтверждён. Изменён только `tests/test_vpn_ui_dashboard.py`
  (`4767be6c…` → `fc8c3ee2…`): тест считает `clicked` без чтения мутирующего
  `source_id` и отслеживает выбор через `currentRowChanged`/`itemData`; дополнительно
  проверяет `source_id` до отпускания, выбор по строке и сброс поиска. Поставка R5 не
  менялась (`delta` 7, `delta4` 1, `names` 39).
- **ANCESTRY=PASS:** `handoff 5732051e… 126 66`; `press dc1b703c… 127 67`;
  `fix 68d80862… 128 68` (SHA-256 `1bc94cce…`).
- **INPUTS=PASS (15):** `candidate.tar` `107e158e…`, `parent.tar` `a3d5e678…`,
  `candidate.tar.gz` `d2024c2c…`, `candidate.sha256` `6cb70bbf…`, `reference.tar.gz`
  `d26f2038…`, `reference.sha256` `cc11330e…1599`, `delta`, `delta4`, `names`,
  `prior-DASHBOARD.xml` `20f1a159…`, `prior-X11.xml` `0daefa31…`,
  `prior-PANEL_STATE.xml` `80a4a6f6…`, `blocked-DASHBOARD.xml` `d52815a0…`,
  `blocked-X11.xml` `a610697c…`, `sources.sha256`
  `d543d98af111a450356913a2144e0b5b82e54cf66268daa29b2e79c65fdc2cf0`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (R4, новый тест) | **12 failed** (33,81 с): все `missing second subscription button` | 1 |
| REPLAY (R5, старый тест, offscreen) | **6 failed, 6 passed** (32,45 с) | 1 |
| REPLAY_X11 (R5, старый тест, xcb) | **6 failed, 6 passed** (44,01 с) | 1 |
| PANEL_STATE | **12 passed** (87,21 с) | 0 |
| DASHBOARD | **128 passed** (290,69 с) | 0 |
| X11 | **34 passed** (181,39 с) | 0 |

- `steps.log`: `CONTROL RC=1`, `REPLAY RC=1`, `REPLAY_X11 RC=1`, `PANEL_STATE RC=0`,
  `DASHBOARD RC=0`, `X11 RC=0`; `IMPORTS=PREFIX` во всех фазах; `C_RC=0`.
- **REPLAY / REPLAY_X11:** падают ровно шесть ключей — `details-mouse`, `details-keyboard`,
  `reorder-mouse`, `reorder-keyboard`, `replacement-mouse`, `replacement-keyboard`; в
  журналах присутствуют `sub:primary`, `sub:backup`, `sub:new`, `clicks`, `:562`, `:571`;
  `hidden`, `third`, `manual` проходят. Строка 562 — `clicks == ["sub:backup"]`, строка
  571 — `clicks == ["sub:new"]`; старый тест читал `switch.source_id` после обработчика.
- **BLOCKED_XML:** `blocked-DASHBOARD.xml` (128 ключей) и `blocked-X11.xml` (34) совпали по
  ключам с новыми выходами; 6 прежних отказов исправлены, остальные 122/28 — passed.

## PRESS: шесть ситуаций × мышь/пробел (12/12)

| Ситуация | Мышь | Пробел | Выбор после отпускания | clicked | currentRowChanged | source_id после | Примечание |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `details` | PASS | PASS | sub:backup | 1 | ["sub:backup"] | sub:primary | поиск очищен |
| `reorder` | PASS | PASS | sub:backup | 1 | ["sub:backup"] | sub:primary | поиск очищен |
| `replacement` | PASS | PASS | sub:new после нового щелчка | 0 до нового щелчка; 1 после | ["sub:new"] | sub:primary | до щелчка выбор не менялся; после — new |
| `hidden` | PASS | PASS | sub:primary (нажатие отменено) | 0 | [] | пусто/скрыта | поиск NL сохранён |
| `third` | PASS | PASS | sub:primary (нажатие отменено) | 0 | [] | пусто/скрыта | поиск NL сохранён |
| `manual` | PASS | PASS | sub:manual | 0 | ["sub:manual"] | пусто/скрыта | поиск очищен |

- **Два успешных перехода:** `details` и `reorder` — один сигнал `clicked`, выбор
  `sub:backup` по `currentRowChanged`, `picker=sub:backup`, поиск очищен, кнопка после
  выбора указывает на `sub:primary`.
- **Четыре отмены:** `hidden` и `third` — нажатие отменено, `clicked=0`, выбор остался
  `sub:primary`, кнопка скрыта, поиск `NL` сохранён; `manual` — выбор `sub:manual`
  (одно изменение строки), `clicked=0`, поиск очищен; `replacement` — до нового щелчка
  `clicked=0` и выбор не менялся, отдельный щелчок даёт один `clicked` и выбор `sub:new`,
  поиск очищен, кнопка снова указывает на `sub:primary`.
- **Итог:** `PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12 CONTROL=12`, 0 POST; кликов ровно один
  на успешный выбор и ноль при отмене.

## Архивы, префиксы и локальные поправки

- **DELTA_R4=PASS:** 766/1. **PREFIX=PASS:** `r4` (R4 `d26f2038…`), `original` (R5 +
  старый тест), `r5` (R5 + исправленный тест); `MANIFEST=MATCH FILES=636`; модули
  до/после совпали: `r4` `56561630…`, `original` и `r5` `2a8c3c4d…`, `original == r5`;
  различие `r4`/`r5` только в `sidebar.py` (`9714079c…` → `a835b2d5…`).
- **Локальная поправка:** в D карточки исход `CONTROL`/`REPLAY`/`REPLAY_X11` сравнивался со
  строкой `"failed"`, тогда как `acceptance_test_gate.read` возвращает `"failure"`. Первый
  прогон прошёл все фазы с ожидаемыми счётчиками, но контракт остановился на строке 15
  (`contract-check.log` содержал traceback); локально три сравнения заменены на
  `"failure"` (тесты, кандидат и пины не менялись), проверка подтверждена на выводе первого
  прогона, затем выполнен полный чистый повтор: `C_RC=0`, `contract-check.log` заполнен.
  Первый прогон сохранён (`vm-serial-run1.log`).

## SHUTDOWN и границы

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1039`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5PFIX_INNER_RC=0`,
  `R5PFIX_END_UTC=04:36:46Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб/nspawn/установки
  на шлюзе. Рабочий шлюз остаётся на R2: `DIRECTORY=NOT_RECHECKED`,
  `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
  `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
  `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
  `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не публикуются; диагностика
  выполнялась только внутри VM.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (126/66, 127/67, 128/68),
`INPUTS=PASS`, `ENVIRONMENT=PASS`, `DELTA_R4=PASS`, `PREFIX=PASS`, `CONTROL=PASS` (12/12
ожидаемых отказов R4), `REPLAY=PASS` (6/6 ожидаемых отказов), `REPLAY_X11=PASS` (6/6),
`PANEL_STATE=PASS` 12/12, `DASHBOARD=PASS` 128/128, `X11=PASS` 34/34, `PRESS=PASS`
(6+6), `PRIOR_DASHBOARD=PASS` 116/116, `PRIOR_X11=PASS` 22/22,
`PRIOR_PANEL_STATE=PASS` 12/12, `BLOCKED_XML=PASS` (128/34, исправлено 6),
`CONTRACT=PASS` (`UNIQUE=140`), `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Исправление теста
устранило шесть отказов в обоих режимах: старый тест на том же R5 воспроизводит ровно те
же шесть падений, исправленный проходит все 128/34 и корректно различает два успешных
перехода и четыре отмены для мыши и пробела. Установка R5 на рабочий шлюз требует
отдельного решения владельца, новой строгой проверки и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `blocked-DASHBOARD.xml` | `d52815a084e9e934335cee2becedbbb1c355351c0a3dad456c7601f46dd865c0` |
| `blocked-X11.xml` | `a610697c431816b475e36193521b4e83327833889f9633a5c979e3b709c47e9e` |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `107e158ed75bcbd9147b14c3929475c7aa1a322823423deb2d0e5c3e10785d41` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `a3d5e678223b078c59ae3d828e419d2f0645610300e07a27d7b1fb151388d4d2` |
| `prior-DASHBOARD.xml` | `20f1a159b927f882291e89fec50f89682b2a528ab7656566829b8d741fad2218` |
| `prior-PANEL_STATE.xml` | `80a4a6f6bf77fb5db8ce4f8fd4ff5da9c4556e59d4bc984859e2fd9621b17771` |
| `prior-X11.xml` | `0daefa3145e3017bb522414c1e48e936c1e3cecf1a9bc4b063ccd1297e983b51` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 25 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `e64afde3f1f560a57d213f639d0da0f6f03851b65bcb8b33bc392cbbda9d5f3d` |
| `CONTROL.xml` | `6404750afade82195fb384c33d15035e13645158aedd88e8b1d5482feb202ce2` |
| `DASHBOARD.log` | `786a5b6e3525c4baf1b13031561249b0713c194ce4b2d0d99467fafe43b1eea1` |
| `DASHBOARD.xml` | `f90ed277b1bbdd6ab1404e1472d7297860361b2d1f69fce3b8400655cd7b1ae8` |
| `PANEL_STATE.log` | `e257dfa6fbe4c413ce0ed5ed9cbbe746cf003a4f0c88064fdcecf11d78f5673c` |
| `PANEL_STATE.xml` | `62e7eb604eaa4b8a07c4278feddd98594945fcf3205ae28f84b2088b63faf361` |
| `REPLAY.log` | `4cf7f6583d3f75313b2fd17cf169e6fbe18118c13ed40589072c0e5c71a462b5` |
| `REPLAY.xml` | `1100f08568782615d9e6d41c3867d1b9f7b6cbb8e31badf36696999fb9ba0d2c` |
| `REPLAY_X11.log` | `2c88efd5c5df49795103c5f25d931678193a4c715d80fc831122e07d5b7ebf0b` |
| `REPLAY_X11.xml` | `6bcf5dadac2208759bbde4754ecf461631fa01116bf957302620d10aae3da9cf` |
| `X11.log` | `2c1548f1f3d94774572decd38d7cd2c412b010a2fb55fee511c0e98a9ce0de22` |
| `X11.xml` | `c44082fc002b457dc1273dccc7821dd4633a03e634df193f44c27bc6bad66150` |
| `contract-check.log` | `85899632ba060a63dc4b2f59600abb48344d50ee7f0ea2de6de05ecf42f3dda3` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `original-modules-after.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `original-modules-before.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `original-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `r4-modules-after.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-modules-before.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `r5-modules-after.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-modules-before.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `steps.log` | `0424616e0c7e7e6d8de4cc4e6c99fb29af679e525ff62356658bd92f0dd24c1c` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `d543d98af111a450356913a2144e0b5b82e54cf66268daa29b2e79c65fdc2cf0` / `1bc94cce473661d0131d68c67fac8671a1255c4f30af75fd004bca33a4dbafd9` |
| `A.log` / `B.log` / `vm-serial.log` | `9e274dc3c0b72f2f52a936715b33038697ff03ead5563b78d42fc8b0425bcbac` / `ca09b639834c34d1ac2f832c1e903270d5dfeba48d5fbc5ee9d719780e2e31e1` / `8c1ffb2f8cc2855d308a0a73c25dced9aafaacd7b57b73a18a43881063019ba9` |
| `vm-serial-run1.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `658c71cd52676ec84fb24559433850ee6525c4399ae72b27e85b7024c150399b` / `83fe3842181ce0666b8113ff6f42b4c273745986e401856c32ce01c829cb37db` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `52b4c273e83f2526026a41b1e6b3ba9e34dc7e3d44709177bfdae4f2d1c41e6b` |
| Исправленный / родительский `test_vpn_ui_dashboard.py` | `fc8c3ee271158f83fcd5aea1f9b11b43fbac26ccf2772b9945b577cb2c14ff77` / `4767be6cfd9c6bcc4911b3f5a197c7065da80f981e8635150b4e9f64f2600a46` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний отчёт MD / JSON | `c038216b2d8c003ff84dde6577bbd3171b481f98158c0aa65c252de687dc0c51` / `3488c08aa1197515420b4c819e27e73b4d79da6f1d01797872a6cd6b186a67f9` |
