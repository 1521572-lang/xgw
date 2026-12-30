# ThinkCentre · P1 · Повторная проверка обеих подписок после перестановки (итог: PASS)

**Итог: PASS.** Повторная приёмка R5 прошла полностью: **BASELINE 112/112,
BASELINE_STATE 12/12, BASELINE_X11 18/18, CONTROL 4/4 ожидаемых отказа
(`missing second subscription button`), REPLAY 1/1 ожидаемый отказ, REPLAY_X11 1/1
ожидаемый отказ, PANEL_STATE 12/12, X11 22/22, DASHBOARD 116/116, SIDEBAR 44/44,
WINDOW 2/2, PANEL 4/4; CONTRACT=PASS UNIQUE=178 PANEL_STATE=12 X11=22 PRESERVED=128
ADDED=4 REGRESSION=46 REPAIRS=1 PARENT_REPLAYS=2**; `PRIOR_XML` 112/112,
`PRIOR_PANEL_STATE` 12/12, `PRIOR_X11` 18/18. Исправленная фикстура сохраняет
`manual` при перестановке подписок и проверяет его удаление отдельным обновлением;
единственный отказ строки 519 воспроизведён на родителе в обоих режимах и устранён в
кандидате. Сборки: R4 `d26f2038…` (2 232 428 Б), R5 `d2024c2c…` (2 233 002 Б), повтор и
сборка родителя совпали с R5; `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только
sidebar `9714079c…` → `a835b2d5…`); три префикса `reference`/`blocked`/`r5` —
`PREFIX=PASS`, модули до/после совпали, `IMPORTS=PREFIX`. Рабочий шлюз и поставляемое
дерево R4 не менялись; гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`), образ не
изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-switch-fixture-2026-12-30-858b4a12` |
| task_sha / task_sha256 | `362cb13e81ad777ea532905c272a2cbb12dbf5f4` / `f8ac57748bafe32731a6047f188987e59fcdc52dcd530dfae9efce390db33885` |
| candidate / candidate_sha | `858b4a122a075760a0de92cd6543b01a98bdb49e` / `858b4a122a075760a0de92cd6543b01a98bdb49e` |
| parent | `63ca7ddb5991f9d0aa42f66666d434e8b9617068` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-switch-fixture-20261230` / `7c12411e889a8feb2f0c4edfc08b8d1d8ce38d097d01b5b0a36200f922ebe8f6` |
| candidate_tar / parent_tar | `c52e26f8d7535e6df824bd579fe3171db436597d99e7c0f236ea61202aa27b88` / `f107277ae928d4a5830511f6f69a177b3eaf7b03e851a476fd196cdc28b52aa9` |
| reference.tar / files | `c651806641b399761b26593bc1b4b0929f4d964b095ad43b94a0353483b8e0fc` / `8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0` |
| dashboard.py / old-dashboard.py / parent-dashboard.py | `326c07a357b5ddbd0e220b738c4f8d54aa4860b70545f9c005a01127dfbc571f` / `5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6` / `459e19a1b95e1f0b9557b994d06f3160df5b48b59d38e19b38a1497a5c9f0ddb` |
| pipeline.py / old-pipeline.py | `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` / `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` |
| prefix.py / sidebar.py / old-sidebar.py | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` / `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` / `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| archive-delta.py / gate.py | `4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867` / `d1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f` |
| gui / control.tar / delta / names | `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` / `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `f4425849ad560b712d483dbd7fe456baf2865fef` / `8a99171cf01669d2be4a93376e9af7d5e36451f19b76ca7def00be190db69510` / `32a0277da035cea5d46fa11b678fff49103e3cf6b35633edaa7d7a2f2f9c7c8a` |
| R4 / R5 / R5 sidecar | `d26f2038…` (2 232 428 Б) / `d2024c2c…` (2 233 002 Б) / `6cb70bbf…` |
| Время | `started_at_utc=2026-12-30T14:52:30Z`, VM `15:40:16–16:06:37Z`, гость `15:42:35–16:06:23Z`, `finished_at_utc=2026-12-30T16:11:24Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `858b4a12…`; изменён
  только `tests/test_vpn_ui_dashboard.py`; поставляемый код R5 совпадает с родителем
  (`63ca7ddb…`), поставка R4 не менялась (`delta` — 7 файлов R2→R4, `names` — 39); бандл,
  архивы, прежние отчёты (`f4425849…`, `a3d7596e…`) сверены.
- **INPUTS=PASS:** 22 входа — `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `c52e26f8…`,
  `parent.tar` `f107277a…`, `reference.tar` `c6518066…`, `control.tar` `fc95fc4d…`,
  `dashboard.py` `326c07a3…`, `old-dashboard.py` `5a3223e2…`, `parent-dashboard.py`
  `459e19a1…`, `pipeline.py`, `old-pipeline.py` `5b49c59c…`, `prefix.py` `abe6c420…`,
  `gui` `42f64410…`, `old-sidebar.py` `9714079c…`, `sidebar.py` `a835b2d5…`,
  `archive-delta.py` `4d9c61cd…`, `gate.py` `d1d42efb…`, `files` `8961e688…`, `delta`,
  `names`, `prior.xml` `9d632707…`, `prior-PANEL_STATE.xml` `52678d65…`,
  `prior-X11.xml` `8bcd7b39…`; `sources.sha256` `9656357a…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none`, вход только для чтения, отдельный носитель результатов (220 МБ);
  `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; расхождений нет.

## Сборки, дельта, префиксы

- **REPACK:** R4 (`build-reference`) — `d26f2038…`, 2 232 428 Б, sidecar `cc11330e…`;
  R5 (`build-candidate`) — `d2024c2c…`, **2 233 002 Б**, sidecar `6cb70bbf…`; сборки
  `build-repeat` и `build-parent` побайтно совпали с R5 (архив и sidecar); `MANIFEST=MATCH
  FILES=636`.
- **ARCHIVE_DELTA=PASS:** `MEMBERS=766 CHANGED=1` — только `vpn_ui/xgw/sidebar.py`;
  `delta.log` `848dd8d5…`.
- **PREFIX=PASS:** три префикса `reference` (R4 + старые тесты), `blocked` (R5 + тест
  родителя для REPLAY), `r5` (R5 + исправленный тест); у всех `PREFIX=PASS`,
  `MANIFEST=MATCH FILES=636`, `IMPORTS=PREFIX`. Модули до/после совпали: `reference`
  `56561630…` (sidebar `9714079c…`), `blocked` и `r5` `2a8c3c4d…` (sidebar `a835b2d5…`);
  различие ровно в sidebar.
- **Исправление фикстуры:** в `reordered` сохранён `manual` (`sources=["backup","primary",
  "manual"]`), добавлен помощник `_select_catalog` с проверкой существования строки;
  удаление `manual` проверяется отдельным обновлением уже после выбора `sub:backup`.

## Фазы

| Фаза | Результат | Итог |
| --- | --- | --- |
| BASELINE | 112 passed (271,96 с) | PASS |
| BASELINE_STATE | 12 passed (86,94 с) | PASS |
| BASELINE_X11 | 18 passed (120,17 с) | PASS |
| CONTROL | 4 failed, 112 deselected (14,66 с); все 4 — `missing second subscription button` | PASS (ожидаемо) |
| REPLAY | **1 failed** (8,25 с): строка 519, `sub:manual` | PASS (ожидаемо, воспроизведение) |
| REPLAY_X11 | **1 failed** (10,62 с): строка 519, `sub:manual` | PASS (ожидаемо, воспроизведение) |
| PANEL_STATE | 12 passed (82,26 с) | PASS |
| X11 | **22 passed** (141,76 с) | PASS |
| DASHBOARD | **116 passed** (283,64 с) | PASS |
| SIDEBAR | 44 passed (18,15 с) | PASS |
| WINDOW | 2 passed (12,16 с) | PASS |
| PANEL | 4 passed (11,68 с) | PASS |
| CONTRACT | **PASS**: `UNIQUE=178 PANEL_STATE=12 X11=22 PRESERVED=128 ADDED=4 REGRESSION=46 REPAIRS=1 PARENT_REPLAYS=2` | PASS |

- `steps.log`: `BASELINE 0`, `BASELINE_STATE 0`, `BASELINE_X11 0`, `CONTROL 1`, `REPLAY 1`,
  `REPLAY_X11 1`, `PANEL_STATE 0`, `X11 0`, `DASHBOARD 0`, `SIDEBAR 0`, `WINDOW 0`,
  `PANEL 0`; `C_RC=0`.
- **CONTROL:** 4 отказа только по `missing second subscription button` (R4 без кнопки
  второй подписки); `CONTROL=EXPECTED_FAILURES 4/4`.
- **REPLAY / REPLAY_X11:** на родителе (R5 + прежняя фикстура) воспроизведён ровно один
  отказ `test_other_subscription_tracks_identity_across_refresh` на строке 519:
  `assert (not False and None == 'sub:manual')` — кнопка видима, `currentData()` None;
  `REPLAY EXPECTED_FAILURE 1/1`, `REPLAY_X11 EXPECTED_FAILURE 1/1`.
- **Кандидат:** все 116/22 проходят; `PRIOR_PANEL_STATE=PASS 12`,
  `BASELINE_STATE PRESERVED 12 ADDED 0`; `PRIOR_X11=PASS 18`,
  `BASELINE_X11 PRESERVED 18 ADDED 4`; `PRIOR_XML=PASS 112/112`.
- **Проверенное поведение:** обе подписки при закрытом списке; кнопка второй подписки
  выбирает каталог даже при нуле ответов, мышь и пробел, одна активация, сброс поиска;
  перестановка подписок сохраняет выбранную `backup`, кнопка меняет текст на `2/2 ·
  primary`; ручной источник скрывает кнопку; удаление `manual` отдельным обновлением
  убирает строку, повторное появление ручного источника возвращает кнопку; скрытие в
  «Подписках», узкие ширины 280/200/280, длинное имя с `&`, отсутствие shortcut; 0 POST.

## Замечания к скриптам карточки (исправлены только в локальных копиях)

1. **A:** `cd "$pin"` стоял до `git show`/`git diff` — PIN выполнен с переносом `cd` после
   git-проверок; пины не менялись.
2. **C, каталоги:** карточка одновременно распаковывала `reference.tar` в
   `$work/reference` и просила `prepare` создать префикс в том же пути (`FileExistsError`).
   Локально исходное дерево распаковано в `$work/reference-src` (архив `reference.tar`),
   сборка сохранена как `build-reference`, префикс — `$work/reference`; тесты и пины не
   менялись.
3. **C, контракт:** строка `dashboard = cases["DASHBOARD"]` перезаписывала
   `dashboard = cases["BASELINE"]`, из-за чего `prior.xml` (112) сравнивался с `DASHBOARD`
   (116). Локально оставлено сравнение с `BASELINE` (112); на выводе третьего прогона
   получено `CONTRACT=PASS`, затем выполнен полный четвёртый прогон в чистой VM:
   `C_RC=0`, `contract-check.log` заполнен. Тесты, проверки и пины не изменялись.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов, новый instance-id; `C_RC=0`,
  `GUEST_INNER_RC=0`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=1581`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; образ
  `56c6af44…` не изменён. XML и журналы сохранены приватно; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS` (R4 `d26f2038…`; R5 `d2024c2c…`, 2 233 002 Б; повтор и parent совпали),
`PREFIX=PASS`, `IMPORTS=PREFIX`, `ARCHIVE_DELTA=PASS` (766/1),
`BASELINE=PASS` 112/112, `BASELINE_STATE=PASS` 12/12, `BASELINE_X11=PASS` 18/18,
`CONTROL=PASS` 4/4, `REPLAY=PASS` 1/1, `REPLAY_X11=PASS` 1/1, `PANEL_STATE=PASS` 12/12,
`X11=PASS` 22/22, `DASHBOARD=PASS` 116/116, `SIDEBAR=PASS` 44/44, `WINDOW=PASS` 2/2,
`PANEL=PASS` 4/4, `PRIOR_XML=PASS` 112/112, `PRIOR_PANEL_STATE=PASS` 12/12,
`PRIOR_X11=PASS` 18/18, `CONTRACT=PASS` (`UNIQUE=178`), `SHUTDOWN=PASS`,
**`OVERALL=PASS`**. Повторная приёмка R5 подтвердила: исправленная фикстура сохраняет
обе подписки при перестановке, воспроизводит единственный отказ родителя в REPLAY/
REPLAY_X11 и проходит все 178 уникальных проверок. Рабочий шлюз не менялся:
`HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `files` | `9656357a55e3ddc5afa5c34afcb6697cf94bb1b2f10c5696ed5549a1750fdd6e` / `8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0` |
| R4-архив / sidecar | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| R5-архив / sidecar (candidate, parent, repeat) | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` / `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `archives.sha256` / `delta.log` | `5d8eb6157829afb1fac30e899bef435d45a85f5f3eed011beac0ca658bc9f73c` / `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `BASELINE.xml` / `BASELINE_STATE.xml` / `BASELINE_X11.xml` | `a4409b4a68136961486c29f01db49ffc52e6d7bc3624e6bd5d622166b4e05bc7` / `091b587deb54ffc4120638690c0daf0a5334e2599878082a8920c3146b462448` / `f1ad8ae84453f3e774ac7fe06a662eed3530469f9ed92bd2ff8be8d4528a3895` |
| `CONTROL.xml` / `REPLAY.xml` / `REPLAY_X11.xml` | `b95d6a86d35425dfd8881abc6ac814b3c583026dbbff769f6b5ed4f88c7792b1` / `3e439437bc31ed7ea850734b314d83ff77d1661f2b98d84c8c15a63b389257f4` / `192318897aabcf4cd42f0e41b0628c846e5e6d4915cbf6f927f105c9a886e10d` |
| `PANEL_STATE.xml` / `X11.xml` / `DASHBOARD.xml` | `f28f2ed3b1563b127e6831258e799a4b8f3d73c8a25af3f633ab7feeb99c2f37` / `c0b6dbbb92de0af2b45463e1b61384ba7bd4b6ac41a153dea69e5045837f4726` / `128b620439a698ebb5565e8d5e216737ab7d10a4d04f8bfafe538bc4da3bb8b9` |
| `SIDEBAR.xml` / `WINDOW.xml` / `PANEL.xml` | `ad14712e73eab1e21f5017387c47abab9e74e60008486bfb2e9081c3bc841892` / `c7503283bf00280770e0c4725f6d4e083a842e23d0e2c6fce040ecb17aeeb34d` / `f6c33d773551b7d9cc6ea18c2ac07873af05f1985684b7d6a2152381f8538776` |
| `BASELINE.log` / `BASELINE_STATE.log` / `BASELINE_X11.log` | `1f1d6700d57223ada6dba5b233d79ded88916df7a4ee4b4ed45ac81265d52b5b` / `b8997f0f6d59709fe1a1437739c2d87be2d88a0422b9bfd9ea53746441f57d09` / `feaa6e03f60738c4bfd15719664480f5098940ac2e9d8ea2aa2ca8ebc8e10615` |
| `CONTROL.log` / `REPLAY.log` / `REPLAY_X11.log` | `cc0dbd06f813bb8bc8eca78c2090c59c97ab66289c24f32d5c3aa7f737ad061b` / `a2cdc4c731f9f6847e227dbd9a2dc4c7ada04e541fef37453a1c15d29d52c613` / `d67fc8fb9de33ff44dc84a3af1a095c219bdf8031a50d12a06e5242c15d62c6f` |
| `PANEL_STATE.log` / `X11.log` / `DASHBOARD.log` | `b8e39c757139e7baf187774262ca20fb90eb88e04baabd7e78c3c18971c29618` / `1c008226fdb954f495cd663f5576224250377784f79d2ea0d770e65d569b000f` / `7798555355b3cbe85ded93ed72a713b9f23f20f2023395b131a2f0069d57311d` |
| `SIDEBAR.log` / `WINDOW.log` / `PANEL.log` | `ee78559de4d9b5aae0956814d8e03244b643f285e099ef292bc0a73cae45ac61` / `56d2d5a115e0a79d8bbca31ff8c817f20e0e6d884fdcabbf68eec9134c7a3da3` / `22c9564d1312bfa3ccd46e6c6a1e3544cc1ba931200ba64d088e132be5e4a388` |
| `reference-modules-before/after` / `blocked-modules-before/after` / `r5-modules-before/after` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` / `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` / `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `reference-stage.log` / `blocked-stage.log` / `r5-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` / `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `REPACK-reference.log` / `REPACK-candidate.log` / `REPACK-parent.log` / `REPACK-repeat.log` | `443bfc75e04b6d42c7219877ff8f068d66f4c869479892bf67a275ac9795a821` / `126600ef39716927785d8e903f12e5efaf8df2e167d96fc69b991a955b008076` / `5c43beb4113bfd94ae71e542da8a417fe61ec6260e46c97d62f3166bdb039a0b` / `bbb7c66a3f9e16913045060dbefb152d9e5eb2bf51d1ccd97ad313c94ec3bc3e` |
| `steps.log` / `contract-check.log` / `C.log` | `cd37634d31d20ed24ebccf9aaeba73e009bd8a4800dcecc1b2f70f9bbf0ab623` / `2eff2557a7a7a5cecb0828cca2b91f486f033cdd580f5ad350a95df83874e98e` / `dbc3f8da1fff826b6c7d4209b57e483855e90a40f62c6852c1646ce5e448f43d` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `e46d2cf372cb78aae278817dc19965e0b0b32da34dc0412d525e4c45d763aa5c` / `838d963c9edf9d9a66bbdd3fdf23bee3b92c42703846a2d4a232fd38f1896ddb` / `66ec85b8c671f1a229f1fceb5b639f6f1d36c50a57d805a099575aba2d11ecd5` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
