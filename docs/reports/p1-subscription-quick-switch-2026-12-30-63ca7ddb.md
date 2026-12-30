# ThinkCentre · P1 · Обе подписки при закрытом списке Qt (итог: BLOCKED — один новый тест удаляет `manual` из состояния)

**Итог: BLOCKED.** R5 и R4 собраны и проверены: **R4 `d26f2038…`** (2 232 428 Б,
sidecar `cc11330e…`) и **R5 `d2024c2c…`** (2 233 002 Б, sidecar `6cb70bbf…`); повторная
сборка R5 побайтно совпала; `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (изменён только
`vpn_ui/xgw/sidebar.py`, `9714079c…` → `a835b2d5…`); `PREFIX=PASS`, модули до/после
совпали, `IMPORTS=PREFIX`. **BASELINE 112/112, BASELINE_STATE 12/12, BASELINE_X11 18/18,
CONTROL — 4 ожидаемых отказа (`missing second subscription button`), PANEL_STATE 12/12,
SIDEBAR 44/44, WINDOW 2/2, PANEL 4/4**; три из четырёх новых тестов проходят. Однако
**один новый сценарий `test_other_subscription_tracks_identity_across_refresh` падает в
обоих режимах**: `DASHBOARD` **115/116**, `X11` **21/22**, `contract-check` остановился
на `steps`; `C_RC=1`. Причина — дефект нового теста: после `reordered` он удаляет
источник `manual` (`sources=["backup","primary"]`), а затем пытается выбрать
`sub:manual`; `picker.findData("sub:manual")` возвращает -1, `currentData()` — None,
кнопка второй подписки остаётся видимой. Все остальные утверждения контракта (178
уникальных, 128 прежних, 4 добавленных, совпадение приоров, CONTROL=4) проверены
структурно и выполнены. Поставляемое дерево R4 и рабочий шлюз не менялись. Гость штатно
выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`), образ не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-quick-switch-2026-12-30-63ca7ddb` |
| task_sha / task_sha256 | `f77dc0a03d967eebeadd57e55e09eed239e4257d` / `a97e7225f1bd3c96dd8bc4e55e33f1a43caecd7ea39f2ebcf18a0e6576ba9acf` |
| candidate / candidate_sha | `63ca7ddb5991f9d0aa42f66666d434e8b9617068` / `63ca7ddb5991f9d0aa42f66666d434e8b9617068` |
| parent | `d922e198b1f341eff357be49e0a46b0bc986be4d` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-quick-switch-20261230` / `fea8754b96239d6569b0ff95b0ff48474bb2407d586068f4ec327c0875fe1517` |
| candidate_tar / parent_tar | `f107277ae928d4a5830511f6f69a177b3eaf7b03e851a476fd196cdc28b52aa9` / `c651806641b399761b26593bc1b4b0929f4d964b095ad43b94a0353483b8e0fc` |
| files / control.tar | `5ae934afbc4952617a6422ac686b362ca0b3a24ae68013653dbc337964d8e8d4` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` |
| dashboard.py / old-dashboard.py | `459e19a1b95e1f0b9557b994d06f3160df5b48b59d38e19b38a1497a5c9f0ddb` / `5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6` |
| pipeline.py / old-pipeline.py | `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` / `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` |
| prefix.py (driver) / gui | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` / `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` |
| sidebar.py / old-sidebar.py | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` / `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| archive-delta.py / gate.py | `4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867` / `d1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f` |
| delta / names | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `a3d7596e15423231978f919d00198f7e937b4f4a` / `f9618b1ef3991cced286d5a2ab838900474983ed2c6adcc713f63e9103e4d407` / `3acbe385d4aab0847de6f2e74836995cda012136551bd811fd2361b21b8ab225` |
| baseline / R4 / R5 / R5 повтор | `ae5c6b30…` (2 210 773 Б) / `d26f2038…` (2 232 428 Б) / `d2024c2c…` (2 233 002 Б) / `d2024c2c…` (совпал) |
| Время | `started_at_utc=2026-12-30T14:02:30Z`, VM `14:05:15–14:29:05Z`, гость `14:07:23–14:28:52Z`, `finished_at_utc=2026-12-30T14:33:00Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `63ca7ddb…`; изменены
  ровно `vpn_ui/xgw/sidebar.py` и `tests/test_vpn_ui_dashboard.py` (в поставке R5 — только
  `vpn_ui/xgw/sidebar.py`); `delta` — 7 файлов R2→R4, `names` — 39; бандл, архивы, прежние
  отчёты (`a3d7596e…`, `1fee0879…`, `268e1fc0…`) сверены. **Примечание к карточке:** в
  блоке A `cd "$pin"` стоял до `git show`/`git diff`; PIN выполнен с переносом `cd "$pin"`
  после git-проверок (пины не менялись).
- **INPUTS=PASS:** 19 входов — `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `f107277a…`,
  `parent.tar` `c6518066…`, `control.tar` `fc95fc4d…`, `dashboard.py` `459e19a1…`,
  `old-dashboard.py` `5a3223e2…`, `pipeline.py`/`old-pipeline.py` `5b49c59c…`,
  `prefix.py` `abe6c420…`, `gui` `42f64410…`, `old-sidebar.py` `9714079c…`,
  `sidebar.py` `a835b2d5…`, `archive-delta.py` `4d9c61cd…`, `gate.py` `d1d42efb…`,
  `delta` `eee1e64b…`, `names` `5c363e68…`, `prior.xml` `9d632707…`,
  `prior-PANEL_STATE.xml` `52678d65…`, `prior-X11.xml` `8bcd7b39…`; `sources.sha256`
  `94be964b…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none` (только `lo`), вход только для чтения, отдельный носитель
  результатов, без общих каталогов; `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; расхождений с
  принятыми проверками нет; Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1.

## Сборки, дельта, префиксы

- **REPACK:** R4 (`build-parent`) — `d26f2038…`, 2 232 428 Б, sidecar `cc11330e…`;
  R5 (`build-candidate`) — `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634`,
  **2 233 002 Б**, sidecar `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581`;
  повторная независимая сборка (`build-repeat`) побайтно совпала с R5 (`cmp` по архиву и
  sidecar). `MANIFEST=MATCH FILES=636`.
- **ARCHIVE_DELTA=PASS:** `MEMBERS=766 CHANGED=1` — единственное изменение
  `vpn_ui/xgw/sidebar.py`; `delta.log` `848dd8d5…`.
- **PREFIX=PASS (два префикса):** `reference` на R4 и `r5` на R5; оба `PREFIX=PASS`,
  `MANIFEST=MATCH FILES=636`; `IMPORTS=PREFIX` во всех фазах. Модули до/после совпали:
  `reference` — `56561630…` (sidebar `9714079c…`), `r5` — `2a8c3c4d…` (sidebar
  `a835b2d5…`); отличие ровно в sidebar. Остальные модули: `watch/panel.py` `957bbe00…`,
  `gui/listing.py` `df40dc03…`, `gui/pages.py` `d7cd319b…`, `watch/status.py` `85b7aa26…`,
  backend `203c7943…`, catalog `c87938a3…`, overview `81e54496…`.

## Фазы

| Фаза | Результат | Итог |
| --- | --- | --- |
| BASELINE | 112 passed (248,95 с) | PASS |
| BASELINE_STATE | 12 passed (82,46 с) | PASS |
| BASELINE_X11 | 18 passed (118,20 с) | PASS |
| CONTROL | **4 failed, 112 deselected** (13,78 с); все 4 — `missing second subscription button` | PASS (ожидаемо) |
| PANEL_STATE | 12 passed (100,31 с) | PASS |
| X11 | **1 failed, 21 passed** (122,18 с) | **FAIL** |
| DASHBOARD | **1 failed, 115 passed** (272,99 с) | **FAIL** |
| SIDEBAR | 44 passed (21,34 с) | PASS |
| WINDOW | 2 passed (10,80 с) | PASS |
| PANEL | 4 passed (12,33 с) | PASS |

- `steps.log`: `BASELINE RC=0`, `BASELINE_STATE RC=0`, `BASELINE_X11 RC=0`, `CONTROL RC=1`,
  `PANEL_STATE RC=0`, `X11 RC=1`, `DASHBOARD RC=1`, `SIDEBAR RC=0`, `WINDOW RC=0`,
  `PANEL RC=0`; `C_RC=1`. `contract-check.log` пуст — скрипт остановился на проверке
  `steps.log` (`X11`/`DASHBOARD` RC=1).
- **Единственное падение (в обоих режимах):**
  `test_other_subscription_tracks_identity_across_refresh` —
  `tests/test_vpn_ui_dashboard.py:519`: `assert not switch.isVisible() and
  picker.currentData() == "sub:manual"` → `switch.isVisible()` True, `currentData()` None.
  Выше по тесту `reordered = dict(state, subscriptions=…[::-1], sources=["backup","primary"])`
  удаляет источник `manual`; затем `pane.sources.setCurrentRow(picker.findData("sub:manual"))`
  получает `-1` (в `sources` нет manual), сбрасывает текущий элемент, и кнопка второй
  подписки остаётся видимой. Это несогласованность данных нового теста, а не дефект
  поставки: при наличии трёх источников (как в исходном `state`) кнопка скрывается, что
  подтверждается прохождением остальных новых тестов и CONTROL.
- **Остальные новые тесты проходят:** `test_other_subscription_switches_without_opening_popup[mouse]`,
  `[keyboard]`, `test_other_subscription_fits_and_keeps_literal_name` (порядок после
  обновления, скрытие при переходе в «Подписки»/на ручной источник, узкое окно 280→200→280,
  длинное имя с `&`, отсутствие shortcut, 0 POST).
- **Структурная проверка контракта (вручную, после остановки contract-check):**
  `DASHBOARD 116, PANEL 4, PANEL_STATE 12, SIDEBAR 44, WINDOW 2` → **178 уникальных**,
  `X11 22 ⊆ 178`; `DASHBOARD − BASELINE = 4` (ровно новые); `CONTROL` = те же 4 ключа,
  все `failure`; `PANEL_STATE == BASELINE_STATE`; `X11 == BASELINE_X11 ∪ added`;
  `X11 − PANEL_STATE = 10` (6 прежних picker + 4 switches), все в `DASHBOARD`;
  `BASELINE_STATE == prior-PANEL_STATE` (12), `BASELINE_X11 == prior-X11` (18),
  `BASELINE == prior.xml` (112); `|BASELINE ∪ PANEL ∪ BASELINE_STATE| = 128`;
  `baseline_state ∩ baseline = ∅`. Не выполнены только подсчёты с участием упавшего теста
  (`DASHBOARD` 116/116, `X11` 22/22) и `steps.log`.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов (200 МБ), новый instance-id;
  `C_RC=1`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=1430`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; образ
  `56c6af44…` не изменён. XML и журналы сохранены приватно; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS` (R4 `d26f2038…`; R5 `d2024c2c…`, 2 233 002 Б; повтор совпал),
`PREFIX=PASS`, `IMPORTS=PREFIX`, `ARCHIVE_DELTA=PASS` (766/1),
`BASELINE=PASS` 112/112, `BASELINE_STATE=PASS` 12/12, `BASELINE_X11=PASS` 18/18,
`CONTROL=PASS` (4 ожидаемых отказа), `PANEL_STATE=PASS` 12/12, `SIDEBAR=PASS` 44/44,
`WINDOW=PASS` 2/2, `PANEL=PASS` 4/4, `PRIOR_XML=PASS` 112/112,
`PRIOR_PANEL_STATE=PASS` 12/12, `PRIOR_X11=PASS` 18/18, **`X11=FAIL`** 21/22,
**`DASHBOARD=FAIL`** 115/116, **`CONTRACT=FAIL`** (останов на `steps`), `SHUTDOWN=PASS`,
**`OVERALL=BLOCKED`**. Причина — удаление `manual` из `sources` в `reordered` внутри
нового теста и последующая попытка выбрать `sub:manual`; поставка R5 работает в остальных
сценариях, R4/R5 сборки воспроизводимы. Рабочий шлюз не менялся: `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `files` | `94be964b4d0bce49392425e77b161f3fda82783980eb91f0a56caed039d62e33` / `5ae934afbc4952617a6422ac686b362ca0b3a24ae68013653dbc337964d8e8d4` |
| R4-архив / sidecar | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| R5-архив / sidecar (обе сборки) | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` / `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `archives.sha256` / `delta.log` | `82abb81ed0d88082146090d54341761d83567a00eedaa14c13988207981ca168` / `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `BASELINE.xml` / `BASELINE_STATE.xml` / `BASELINE_X11.xml` | `78a700771b2009757f0a9163bda4897f26ba9682086a53ed3e1770b840e89c99` / `dad8a5f2100058b1826e904d83979329fe78ab41667571132eb8a9812c438192` / `aed7e738f5e62301e8b8f0f7fa4aea28500ba4918c6b9e8e822d799461f1ee5c` |
| `CONTROL.xml` / `PANEL_STATE.xml` / `X11.xml` | `0971cef3f950d678cb5741414ae6b1e5330963a1b4f6487b258f9d1bd7bf8d46` / `c211a9107a2557d0a355f0a5c4868e6fe51e2351f6157690b9c9efa6083b1d4c` / `08f522868abe1c33e7d49bbc513c923312c690fdba4051059de1717afba7660f` |
| `DASHBOARD.xml` / `SIDEBAR.xml` / `WINDOW.xml` / `PANEL.xml` | `e2646ce98e48424e7d8bc83d2e2aeab0348a3660afc24df7016e7f4f8c462d2d` / `d672b34acdc3be8c2ad6ca2d1f2bd4668850b501096cd55905c6c5923a7837e1` / `94c616be91d65d7a112a8ec8e9b2fd283f839a33a3835cf1e33e2ad0cdd5cc8d` / `73a6d01f848e29e38057ea48f5d3b9417625990a2abc9c0c112fef2e9c29231c` |
| `BASELINE.log` / `BASELINE_STATE.log` / `BASELINE_X11.log` | `face01d631e902ed29a0baf204f7954f7392dbd4a185d7a47ee5799e59f9b160` / `252dff4c4d8a84182024a4ba2d3685ff951b79235dca3d307be1e3d5aea74031` / `c8ae2fa21503ac144123bd20a5d10307502833d8d00cbd8115fddd53b2533799` |
| `CONTROL.log` / `PANEL_STATE.log` / `X11.log` | `1a928ff728e30a278f17448584991a000e88f17e09e708b66d6ee609fd473333` / `6928cec6f45f54137725a177affe16755f2cb40c973e8dd93333d20a47dfbd09` / `abc368082e06108b41d2bdb532b9d22fa4da86c2ee4d5e02e61f79eae9dfb32b` |
| `DASHBOARD.log` / `SIDEBAR.log` / `WINDOW.log` / `PANEL.log` | `b6ebf2e6e42ce6c8a1ccb7240a8c0fe39010208c9346abaed7ce2c0f36d95120` / `d61934db99ee9971f98223355dddeb98baec36ada8f50bf73c047f12b9ee93e8` / `5e2518a4dfa35d633b039f69653bc29e6086e9e3d6281e98024b3040aabb19da` / `51380953a2d20167c67f3aa1c2ae8f81e8be08358539cee95020802fe989fa19` |
| `r5-modules-before/after` / `reference-modules-before/after` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` / `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` (до и после совпали) |
| `r5-stage.log` / `reference-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` / `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `REPACK-parent.log` / `REPACK-candidate.log` / `REPACK-repeat.log` | `5a98b6e68ab6fbf869cf5b590a84b8a96f566595f468366e5c90a1cc7535fdf7` / `a687e85b82be2a9cae5669ba4763308b6a40d9222e92dec1b598b07b54164b64` / `c9f5cc16496710efc4d1b365555fe60c46a57cef8c9bfefc8815805562777a6e` |
| `steps.log` / `contract-check.log` / `C.log` | `05cffbe19ec1300d21bd626d47cb6a72d354cae7f393944169fcd795a78d65ee` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `08d5a796411d0ec7716e2333119af9e8a10f66eef5c1fdb42f7221cf045a486e` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `658b438598c1318c23b9d6d62c4a6d22cbc7fd964ffb2f28107147b78bbf72c6` / `7f7792000e20e0ee3246a7047b7da2c764dc233499db7a2131b55f2da40b7bdf` / `f8c8dbd58156b1f3aab26c38e1734250b18fc130e0e502a1574ea3a110e4db6f` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
