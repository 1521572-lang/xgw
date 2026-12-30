# ThinkCentre · P1 · Повторная приёмка архива R5 после исправления порядка объявления (итог: PASS)

**Итог: PASS.** Кандидат `5823730c…` перенёс блок `SUBSCRIPTION_CHOICES` выше
`SUBSCRIPTION_INPUT`; на прежнем родителе `fb4d12d5…` ошибка воспроизведена, на кандидате
**HELPER 83/83** (78 прежних + 5 новых ключей `subscription-switch`), **STABLE_HELPER
78/78**, **PARENT_HELPER — 1 ожидаемая ошибка сбора** (`NameError: SUBSCRIPTION_CHOICES`
на строке 57, RC=2). Qt- и архивные фазы прошли полностью: **BASELINE 112/112,
BASELINE_STATE 12/12, BASELINE_X11 18/18, CONTROL 4/4 ожидаемых отказа,
PARENT_DASHBOARD 116/116, PARENT_X11 22/22, PANEL_STATE 12/12, X11 22/22,
DASHBOARD 116/116, SIDEBAR 44/44, WINDOW 2/2, PANEL 4/4; LEGACY 10 групп / 25 проверок,
RELEASE 18 групп / 35 проверок; PACKED=PASS LEGACY=25 SWITCH=35 DISTINCT=21 EXTRA=5
BACKENDS=2; CONTRACT=PASS UNIQUE=178 PRESERVED=128 X11=22 HELPER=83 COMBINED=261
REPAIRS=1 REPRODUCED=1.** Приоры 116/12/22 совпали; `packed.sha256` (56 строк) и
`results.sha256` (51 строка) проверены; `C_RC=0`, `SHUTDOWN=PASS`. Сборки: R4
`d26f2038…` (2 232 428 Б), R5 `d2024c2c…` (2 233 002 Б), parent/repeat совпали;
`ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`; три префикса `reference`/`staged`/`r5` —
`PREFIX=PASS`, модули до/после совпали. Рабочий шлюз и поставляемое дерево R4 не менялись;
гость штатно выключен (`QEMU_RC=0`), образ не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-packed-order-2026-12-30-5823730c` |
| task_sha / task_sha256 | `4b3cea20ce02e710bbedd6dcb4eaafdb282c2793` / `b75e31f6ec2b048dc549e3c0bf9734de8fee004cf5fa5dfda62dfbb30951dd27` |
| candidate / candidate_sha | `5823730c3e242799343a09dde2ca24706f88320b` / `5823730c3e242799343a09dde2ca24706f88320b` |
| parent / legacy / reference | `fb4d12d58967dcf6493e89fd4b5f449cf20fc83b` / `858b4a122a075760a0de92cd6543b01a98bdb49e` / `d922e198b1f341eff357be49e0a46b0bc986be4d` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-packed-order-20261230` / `55f82770e77c942951ed8b3f23bd621762606816053868d8697c0ef23f2e5a8d` |
| candidate_tar / parent_tar / legacy_tar / reference_tar | `3d001a67…` / `d278143c…` / `c52e26f8…` / `c6518066…` |
| files / gui / control.tar | `511d6836…` / `42f64410…` / `fc95fc4d…` |
| dashboard.py / parent-dashboard.py / old-dashboard.py (R4) | `326c07a3…` / `326c07a3…` / `5a3223e2…` |
| archive_gui.py / parent_archive_gui.py / legacy_archive_gui.py | `301d4284…` / `301d4284…` / `ccc2a469…` |
| test_archive_gui.py / parent_test_archive_gui.py / legacy_test_archive_gui.py | `6229b2f0…` / `1dde893f…` / `0bbc7961…` |
| archive_delta.py / gate.py / prefix.py / pipeline.py | `4d9c61cd…` / `d1d42efb…` / `abe6c420…` / `5b49c59c…` |
| prior_report_sha / MD / JSON | `eba130abf2c2c2daf2c24dc469df1a296514ae88` / `74e6dbd4e503a397dd652523f2a989c66918d11d51dd0b4dcc07c634cfc9dc7f` / `14cd55427560ea01f5a140d1e616196a58cf2b38fa236ad7333def9ab6f21545` |
| R4 / R5 / sidecar | `d26f2038…` (2 232 428 Б) / `d2024c2c…` (2 233 002 Б) / `6cb70bbf…` |
| Время | `started_at_utc=2026-12-30T18:52:30Z`, VM `19:39:56–20:21:11Z`, гость `19:41:59–20:20:57Z`, `finished_at_utc=2026-12-30T20:23:24Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `5823730c…`; изменён
  только `tests/test_release_archive_gui.py` (6 строк перенесены, +6/−6), модуль
  `release_archive_gui.py` `301d4284…` совпадает с родителем; поставка R5 `d2024c2c…`
  совпадает с принятой, поставка R4 не менялась (`delta` — 7 файлов R2→R4, `names` — 39);
  бандл, архивы и прежний отчёт `eba130ab…` сверены.
- **INPUTS=PASS:** 29 входов — `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `3d001a67…`,
  `parent.tar` `d278143c…`, `legacy.tar` `c52e26f8…`, `reference.tar` `c6518066…`,
  `control.tar` `fc95fc4d…`, `dashboard.py`/`parent-dashboard.py` `326c07a3…`,
  `old-dashboard.py` `5a3223e2…`, `prefix.py` `abe6c420…`, `pipeline.py`,
  `old-pipeline.py` `5b49c59c…`, `gui` `42f64410…`, `old-sidebar.py` `9714079c…`,
  `sidebar.py` `a835b2d5…`, `archive-delta.py` `4d9c61cd…`, `gate.py` `d1d42efb…`,
  `archive-gui.py`/`parent-archive-gui.py` `301d4284…`, `test-archive-gui.py`
  `6229b2f0…`, `parent-test-archive-gui.py` `1dde893f…`, `legacy-archive-gui.py`
  `ccc2a469…`, `legacy-test-archive-gui.py` `0bbc7961…`, `files` `511d6836…`, `delta`,
  `names`, `prior.xml` `128b6204…`, `prior-PANEL_STATE.xml` `f28f2ed3…`,
  `prior-X11.xml` `c0b6dbbb…`; `sources.sha256` (29 строк)
  `2249d71cc73733eaed6d359216d85f2dd259c54d9683dde2e662b606379bb7e9`.
- **IMAGE=PASS:** образ `56c6af44…`; оверлей, instance-id, KVM, 4 vCPU, 4096 МБ,
  `-nic none`, вход только для чтения, отдельный носитель результатов (280 МБ);
  `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; расхождений нет.

## Сборки, дельта, префиксы

- **REPACK:** R4 (`build-reference`) — `d26f2038…`, 2 232 428 Б, sidecar `cc11330e…`;
  R5 (`build-candidate`) — `d2024c2c…`, 2 233 002 Б, sidecar `6cb70bbf…`; `build-parent`
  и `build-repeat` побайтно совпали с R5; `MANIFEST=MATCH FILES=636`.
- **ARCHIVE_DELTA=PASS:** `MEMBERS=766 CHANGED=1` — только `vpn_ui/xgw/sidebar.py`.
- **PREFIX=PASS:** `reference` (R4, `56561630…`), `staged` (R5 + прежний тест) и `r5`
  (R5 + исправленный тест) — `2a8c3c4d…`, `staged == r5`; модули до/после совпали;
  различие `reference`/`r5` только в sidebar `9714079c…` → `a835b2d5…`; `IMPORTS=PREFIX`
  во всех обычных фазах.

## Фазы

| Фаза | Результат | Итог |
| --- | --- | --- |
| BASELINE | 112 passed (254,55 с) | PASS |
| BASELINE_STATE | 12 passed (85,11 с) | PASS |
| BASELINE_X11 | 18 passed (113,33 с) | PASS |
| CONTROL | 4 failed, 112 deselected (12,49 с): `missing second subscription button` | PASS (ожидаемо) |
| PARENT_DASHBOARD | 116 passed (251,37 с) | PASS |
| PARENT_X11 | 22 passed (135,11 с) | PASS |
| STABLE_HELPER | **78 passed** (14,92 с) | PASS |
| PARENT_HELPER | **1 error, 0 collected** (1,75 с): `NameError` строка 57 | PASS (ожидаемо) |
| HELPER | **83 passed** (11,78 с) | PASS |
| LEGACY | 10 групп / 25 проверок | PASS |
| RELEASE | 18 групп / 35 проверок | PASS |
| PANEL_STATE | 12 passed (71,57 с) | PASS |
| X11 | 22 passed (126,16 с) | PASS |
| DASHBOARD | 116 passed (257,26 с) | PASS |
| SIDEBAR | 44 passed (18,91 с) | PASS |
| WINDOW | 2 passed (14,28 с) | PASS |
| PANEL | 4 passed (13,53 с) | PASS |

- `steps.log`: 17 строк — все ожидаемые коды (`CONTROL RC=1`, `PARENT_HELPER RC=2`,
  остальные `RC=0`); `C_RC=0`.
- **PARENT_HELPER:** `tests/test_release_archive_gui.py:57` —
  `SUBSCRIPTION_INPUT = SUBSCRIPTION_CHOICES + (` → `NameError: name
  'SUBSCRIPTION_CHOICES' is not defined`; в XML ровно 1 testcase с `error`, без
  `failure`/`skipped`; совпали `ERROR collecting tests/test_release_archive_gui.py`,
  `1 error`, строка 57 и фрагмент `SUBSCRIPTION_INPUT = SUBSCRIPTION_CHOICES +`.
  `PARENT_HELPER=EXPECTED_COLLECTION_ERROR RC=2 LINE=57`.
- **HELPER:** 83/83 (78 STABLE сохранены + 5 новых
  `test_gui_rehearsals_check_installed_modules[subscription-switch-…]`:
  `False-0-0`, `True-0-0`, `True-0-None`, `True-1-1`, `True-77-77`);
  `HELPER=PASS STABLE=78 CURRENT=83 NEW=5`.
- **Архив:** `LEGACY PASS 10 25`, `RELEASE PASS 18 35`;
  `PACKED=PASS LEGACY=25 SWITCH=35 DISTINCT=21 EXTRA=5 BACKENDS=2`; 21 уникальный ключ,
  5 новых, все входят в `DASHBOARD`; X11-группы равны offscreen; `IMPORTS=INSTALLED_PREFIX`
  в каждом из 28 журналов; `ARCHIVE=PASS SHA256=d2024c2c…`, `MANIFEST=MATCH FILES=636`,
  `PREFIX=PASS`, `PACKED_*_BYTES=MATCH`, `PACKED_GUI=PASS` в обеих сводках.
- **Проверки контракта:** `CONTROL=EXPECTED_FAILURES 4/4`;
  `PRIOR_PANEL_STATE=PASS 12` (PRESERVED 12), `PRIOR_X11=PASS 22` (PRESERVED 22),
  `PRIOR_XML=PASS 116/116`; `unique 178`, `X11 ⊆ 178`, `X11 − PANEL_STATE = 10`
  (6 picker + 4 switches), `BASELINE ∪ PANEL ∪ BASELINE_STATE = 128`,
  `COMBINED=261` (178 + 83); `LEGACY` — подмножество `RELEASE` с равными ключами.
- **Хеши архива:** `packed.sha256` — ровно **56** строк (28 XML + 28 журналов по именам),
  `sha256=e1b15479…`, проверен `sha256sum -c`; `results.sha256` — 51 строка,
  `f8b06f19…`, проверен. В `legacy/` 20 файлов (10 XML + 10 журналов), в `release/`
  36 файлов (18 XML + 18 журналов), посторонних файлов нет.
- **Замечание к карточке:** в контракте `dashboard = cases["BASELINE"]` сравнивался с
  `prior.xml` (116). Первый полный прогон прошёл все 17 шагов, но остановился на этом
  сравнении (`C_RC=1`, пустой `contract-check.log`); локально заменено на
  `cases["DASHBOARD"]` (одна строка, тесты/пины/кандидат не менялись), исправленная
  проверка подтвердила `CONTRACT=PASS` на выводе первого прогона, затем выполнен полный
  повторный прогон в чистой VM: `C_RC=0`, контракт и `PACKED=PASS` заполнены, `packed.sha256`
  и `results.sha256` проверены. Результаты второго прогона приведены выше; артефакты
  первого сохранены приватно.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов, новый instance-id; `C_RC=0`,
  `GUEST_INNER_RC=0`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=2475`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; образ
  `56c6af44…` не изменён. XML и журналы сохранены приватно; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS` (R4 `d26f2038…`, R5 `d2024c2c…`, parent/repeat совпали),
`PREFIX=PASS` (три префикса), `IMPORTS=PREFIX`, `ARCHIVE_DELTA=PASS` (766/1),
`BASELINE=PASS` 112/112, `BASELINE_STATE=PASS` 12/12, `BASELINE_X11=PASS` 18/18,
`CONTROL=PASS` 4/4, `PARENT_DASHBOARD=PASS` 116/116, `PARENT_X11=PASS` 22/22,
`STABLE_HELPER=PASS` 78/78, `PARENT_HELPER=PASS` 1/1 ожидаемая ошибка,
`HELPER=PASS` 83/83, `LEGACY=PASS` 10/25, `RELEASE=PASS` 18/35,
`PANEL_STATE=PASS` 12/12, `X11=PASS` 22/22, `DASHBOARD=PASS` 116/116,
`SIDEBAR=PASS` 44/44, `WINDOW=PASS` 2/2, `PANEL=PASS` 4/4, `PRIOR_XML=PASS` 116/116,
`PRIOR_PANEL_STATE=PASS` 12/12, `PRIOR_X11=PASS` 22/22, `CONTRACT=PASS` (`UNIQUE=178`,
`COMBINED=261`), `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Порядок объявлений исправлен:
родительская ошибка сбора воспроизведена, кандидат проходит все 83 проверки Helper и все
178 Qt-сценариев; архивный обработчик R5 в обоих режимах (25/25 и 35/35) подтверждён.
Рабочий шлюз не менялся: `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

## 15 отдельных JUnit в корне результатов и журналы (полные SHA-256)

| Фаза | JUnit XML SHA-256 | Журнал SHA-256 |
| --- | --- | --- |
| BASELINE | `42b5cd8b768b3f68a3879ddb344058baf36dde7f4b90a4187527797959e3a763` | `d1cfc917493ed2eafe062b4d573ca62c8b2476cae1b273f78bbc1721950de7d5` |
| BASELINE_STATE | `82bcfa9d535046d84ab2ff8aa98c7d148700b0c8ce8d436ce99de36c14e28b61` | `26d50e850781ab3ee1081f5a6d625b879ae2194bfd04daf85073caf383ada3ef` |
| BASELINE_X11 | `47594db0b16e9456630d7ed2acc1d0228287d44035abe6c9c8ea15405569b51c` | `b070f78103681c0b579f1649ff61a7360fa2336cdd15219f5846b4d851eedf03` |
| CONTROL | `49dad17cbe1138cc2a0afb3e2f0b1b2db3c1cfd137b33048097287b920ca3d89` | `365fc3cec76298d344017e11b83d09ae077608abbf6c5247bb2b0d8fcaffcc47` |
| PARENT_DASHBOARD | `a6e31efc46eb1e2cd95f16316e1cf5fbc01e9da8619c107c761da8b941269ff3` | `7c9316d11efbf3a45dc8aa15dae01b1b3e7c304434c1a5705aca16c41f8ec99b` |
| PARENT_X11 | `77c1e6baa29da62c73cf46f6d38ef5dea06ff574aa2efd36346ee1b0124f8167` | `8a60d1f6ad67e25e804074dc902afcf5f9ee0ce9c4608ccd216cb3b28c22455f` |
| STABLE_HELPER | `288edb5606e80060ffe0088a460b9ba80ad92daf48559480f8e52775f705e26e` | `43eee372a37726f4e5b2d4855d965014ee2dbf61d59a677559f6beae2e9c48cf` |
| PARENT_HELPER | `fea078adec5ece5e78ce3e9068c259a87fef7c742b8adf41f16434f7a406719e` | `d4e08c7cd478c851240fa4be57ed3a9a8e1a4ad28329f5570929973f74c80b07` |
| HELPER | `36477ae781273e9da373d00e8140b34d1e2d74c4197b86b170325c07386246a9` | `6f9149db724d9a2ecb946d1e669181a634dd3e74352caeac7ad964214f0ae9c9` |
| PANEL_STATE | `80a4a6f6bf77fb5db8ce4f8fd4ff5da9c4556e59d4bc984859e2fd9621b17771` | `241158fded0a0f8f4d46c49c8af784905b5ab6b4aec53fab7a4ac137ab748f5f` |
| X11 | `0daefa3145e3017bb522414c1e48e936c1e3cecf1a9bc4b063ccd1297e983b51` | `979d929ea37fc5db20032915decd6a1903672bc9a1feadb185e70c4a450b6f91` |
| DASHBOARD | `20f1a159b927f882291e89fec50f89682b2a528ab7656566829b8d741fad2218` | `cbb769f185d070e7a807e32ecd2525e01345f1769232f9e4d90775c9e143b3c7` |
| SIDEBAR | `261cbcd59f2ed6498851d383cb93bedb98a86a684949a57670d7966bac082f42` | `65640834f5c666e0b59b0e286cd409be0071c585ba35f0e25d14ff2048fadd12` |
| WINDOW | `86e1b920b80108892dffe07e9eea483b1a2732e536f2128a7c29280649f62827` | `d05bb2d878c9c25df797a3c32ff5aa61a34682ac027ceaa95c3b77f8384ee636` |
| PANEL | `6750efbd5641168bf586aedf65b068b45cd1939ccfe4b39faa906ad69232e89c` | `4f32ec1e96f77da15b0cd25076dd0c32690fee2339aad4d7b4bd1b3850ffa29c` |

## Все файлы `legacy/` (10 XML + 10 журналов, полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| legacy/PACKED_DEGRADED.log | `c1887730b2146e015301ee806166a2126e8f831ea474ac9b6b7bbca134025224` |
| legacy/PACKED_DEGRADED.xml | `a9756732b3e794efcd226ef175952531a42fdb5a63e1bb37cee002e37926d6f3` |
| legacy/PACKED_MOUSE_HANDOFF.log | `c4440d91a40ccecc79f7d96ab64cfd2a9762e9e8e65791cc8f2083b864d03087` |
| legacy/PACKED_MOUSE_HANDOFF.xml | `9e8feeb5f84e362e52b90a2977ad517d76ab33f3f8102495a766decb3d6ff3c8` |
| legacy/PACKED_SUBSCRIPTION_COUNT.log | `10b4782a2a7ea30bdec890238c7a43d18fbcaf3518047b65454f712e170ddf25` |
| legacy/PACKED_SUBSCRIPTION_COUNT.xml | `6f450e90b1d37dad0191b0a359f6f92950d1fe099268fcc69f957b6fc687d0c4` |
| legacy/PACKED_SUBSCRIPTION_COUNT_X11.log | `862eceea6156122fafe26d0834e3a96dcd7af62c8d1aae136c936409fc7d654f` |
| legacy/PACKED_SUBSCRIPTION_COUNT_X11.xml | `4861dcb8f0feee596531ff0e63651514efb8844fe1c405fcfbaf339ba5f25154` |
| legacy/PACKED_SUBSCRIPTION_INPUT.log | `946da346c3003eaa71e86178d758dd69facc6a55d67f68efd1c700bb463693ca` |
| legacy/PACKED_SUBSCRIPTION_INPUT.xml | `5df809746db18a1b8cff11c68815a8878e0509dec27bc765acc8046e5b638ff7` |
| legacy/PACKED_SUBSCRIPTION_INPUT_X11.log | `890e24ce4c6d3f17884e9698ccf7def53c1bc0e438c19b8d8a1eab9548aa53be` |
| legacy/PACKED_SUBSCRIPTION_INPUT_X11.xml | `57f30eb7c1b7970d06068fe2ea00b534d06dc4bcf7d38e2e12d4dbff6b73abe4` |
| legacy/PACKED_SUBSCRIPTION_MAP.log | `dd2192c0b80e0e65cfe4c3025ae56bec22c52139737d64e79043f0b1ccd84699` |
| legacy/PACKED_SUBSCRIPTION_MAP.xml | `011992b94d7d963b80a8b698307729a32d14af6b34dc3ff37e6b539cb475fe32` |
| legacy/PACKED_SUBSCRIPTION_MAP_X11.log | `497653c8eea520db67d7385e70661e1f0580e172868348cf33e3a809e96b21fa` |
| legacy/PACKED_SUBSCRIPTION_MAP_X11.xml | `c3f5adf5e6c8ccadcf9e420ac63d8730f4169e8dd7cef8498986b2935dc21f86` |
| legacy/PACKED_SUBSCRIPTION_PICKER.log | `185b5df4b94b0bdb852ce858298f22f3e4f926b585d1fab4c26cc2d390ebb3db` |
| legacy/PACKED_SUBSCRIPTION_PICKER.xml | `5da8e5a6f0da06a70566f190a60d28ac140a4664dfa9774350dd934803749a99` |
| legacy/PACKED_SUBSCRIPTION_PICKER_X11.log | `f8898d019f2b4b19537056d649006621a5f33e954496f5bab13b90c8143ab65e` |
| legacy/PACKED_SUBSCRIPTION_PICKER_X11.xml | `01233f55248c99772a2ba7b9ce929e5d3b0168fc52ec471ee53555d551feea5c` |

## Все файлы `release/` (18 XML + 18 журналов, полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| release/PACKED_DEGRADED.log | `a1c071c64aaafdf6ff9d4b2adb0bed470f458266778468888fc75d747a00f87a` |
| release/PACKED_DEGRADED.xml | `31c575eb113420efb8675da3c7f40a41372d20b056bc0ab66fb80fcaad5d68b2` |
| release/PACKED_MOUSE_HANDOFF.log | `2f6e4d555cf77af98f8aecb8dfe768456fd628de74e1d228f214de165e46af67` |
| release/PACKED_MOUSE_HANDOFF.xml | `ef4c8cdb5b0dcdeee1bb1cc3f9d1c11dd52902768c3a4a18c0f256c27d810db0` |
| release/PACKED_SUBSCRIPTION_COUNT.log | `a934bb69fd221284f0c52957ed234af8a84f52a142cf5ddbf7556a72d5c14271` |
| release/PACKED_SUBSCRIPTION_COUNT.xml | `8f00e4ac7033246acc134e9f93fa01569d883f906e764ebc70ae66a8524c4e66` |
| release/PACKED_SUBSCRIPTION_COUNT_X11.log | `4df426b9ec479a9ebc1c62f0f58bb88f3a7896fc677f85a1aad963332b869447` |
| release/PACKED_SUBSCRIPTION_COUNT_X11.xml | `5164e1b935472a296e265e06623e5b51a3dfdb1227e1de56e94c7942103e1e39` |
| release/PACKED_SUBSCRIPTION_DIRECTORY.log | `912f49ac3c7f41fb55d8c921edd9d7675c7d589f93741f85d4b0a6ff2956b00b` |
| release/PACKED_SUBSCRIPTION_DIRECTORY.xml | `2f51e9ca01d6a32a02f6bd26b6f9f1a196c37403918e23730e08e6e52c063211` |
| release/PACKED_SUBSCRIPTION_DIRECTORY_X11.log | `5890d456c83970bad448097ce40b1eeaead7425dcfb4d338ccaf45e2c33697ba` |
| release/PACKED_SUBSCRIPTION_DIRECTORY_X11.xml | `0cfce13e91ead6417c61d2c4c5feeb5fc5a25cc28174e3db8881e5e9eb834bba` |
| release/PACKED_SUBSCRIPTION_IDENTITY.log | `72d9b7c5d84556a1c4f997b74a6bafb999c5464df61f38f300579a203f31f5d2` |
| release/PACKED_SUBSCRIPTION_IDENTITY.xml | `8c0211bc6879ffe2f3e0e8b64176f0a9824ab1a8cc7d5950f71a127a08aa942d` |
| release/PACKED_SUBSCRIPTION_IDENTITY_X11.log | `69d96afa027d16f79a55802f166acb338228ab4f4e9f3fe2783ac9ba53f35719` |
| release/PACKED_SUBSCRIPTION_IDENTITY_X11.xml | `104b8c89e5b2fdc7f6e3c875048763471f683e679c58298b755ba17c80e9dc54` |
| release/PACKED_SUBSCRIPTION_INPUT.log | `d727ab9ef3f068fde1909a47d8b72c94075d4342ab90affe6491a7b09a63c6bb` |
| release/PACKED_SUBSCRIPTION_INPUT.xml | `60245b406d008905305e23193a6f99301c4b354dfb3198b4fc15ffe262e32019` |
| release/PACKED_SUBSCRIPTION_INPUT_X11.log | `0e5198814dcfa5abef1125f39514f28a77439888fc03eda479e7a39a08358ae4` |
| release/PACKED_SUBSCRIPTION_INPUT_X11.xml | `42826f11dcaa85a692cb715b08563b88abec7c376a509d203d15432f28464bc8` |
| release/PACKED_SUBSCRIPTION_MAP.log | `ba4695878cc5cdbb60a6d0595a846c21c58f3193272d21bae9202fe3c7a89238` |
| release/PACKED_SUBSCRIPTION_MAP.xml | `5b86d66827ad210251838c26dba135d3e6d35bff5b7460f33b6ccb46b9490821` |
| release/PACKED_SUBSCRIPTION_MAP_X11.log | `c57e177468f5ee437d7cf9526277d57e126042623da058fa14ce4c13987c07e8` |
| release/PACKED_SUBSCRIPTION_MAP_X11.xml | `f8518b10b395841c65b69c92aa537cfa7cb4cb97829d8ee204fe32d391cbb823` |
| release/PACKED_SUBSCRIPTION_NAME.log | `30b6d79e47e2b435c23dd578805f305b171204a1920bfb54a88ee33690bf3334` |
| release/PACKED_SUBSCRIPTION_NAME.xml | `375811e174e05656b56cf9c45fc2476dacde5bdceb6496ba6a5a83ec678f9284` |
| release/PACKED_SUBSCRIPTION_NAME_X11.log | `7385d2282d776766c748443c6c8a42bb1e2a8ac3114ef46f3ee719100619edb0` |
| release/PACKED_SUBSCRIPTION_NAME_X11.xml | `430f179a6a2ac76e50504e530aac6d5eb3c8bcb656b418e52d639d55b33b0b9f` |
| release/PACKED_SUBSCRIPTION_PICKER.log | `1761c6167e7876e9203d53fe560141a29811ce7e881810dd9ae796f015996605` |
| release/PACKED_SUBSCRIPTION_PICKER.xml | `c68bfe4d514f42c33e190584d26a0c8e2e6597aad55b79fce00bcb70e387cf24` |
| release/PACKED_SUBSCRIPTION_PICKER_X11.log | `cd9c0814e02f86a6a71271dd19c66165c375f6927afc7a5628ea322854f2b287` |
| release/PACKED_SUBSCRIPTION_PICKER_X11.xml | `223006cb293fe0f1159b7fa12db203aeec7c4317b274e2ee5f5ce9df1de5265d` |
| release/PACKED_SUBSCRIPTION_SWITCH.log | `3848ace164996334f8d4f4159838ca62e0ed08b146ae81a11e9a7e2b78031bca` |
| release/PACKED_SUBSCRIPTION_SWITCH.xml | `e448be029e23de0a3d6e161155295c8c82922fc6cc95b82fa7f2772c4f4a5e91` |
| release/PACKED_SUBSCRIPTION_SWITCH_X11.log | `5386750c496679721314ac15e7c8fe7c3265e02d37aca5153ae9d3cbd93bf98f` |
| release/PACKED_SUBSCRIPTION_SWITCH_X11.xml | `31214b0c43b163ade5402a8d440aa554ea357bca6e8a4584c6ac7c6d6f02f2f4` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `steps.log` | `0b1d6a7987e38fd2b2fda6d9afa9272fe5df5fa190e4e16f1c4c397464356dde` |
| `contract-check.log` | `2fbf49f2fa42bda82f13097f9dc135541217718d26f25ddbb8dad2e1da285e58` |
| `C.log` | `7c97fea35d5ec21cc9cb88bf2a13f083b800b1539702f5a5a08f5cb156a40b2b` |
| `packed.sha256` (56 строк) | `e1b15479398211fd064326243de1ffabd09b8a0fcd91fcbf6be24dfbadb39b56` |
| `results.sha256` (51 строка) | `f8b06f19246ea67439a00c062d98be0bfa25407978f4d582e6a603136d30dfe7` |
| `LEGACY.log` / `RELEASE.log` | `0c4f0a64f21235b53875a323415473494de55f0b11f92597ece8b0ad399dc353` / `2203e320183fe02bef18cfd33c25ea0f7872d2dd70ce825537263c1d678b2513` |
| `PARENT_HELPER.xml` / `PARENT_HELPER.log` | `fea078adec5ece5e78ce3e9068c259a87fef7c742b8adf41f16434f7a406719e` / `d4e08c7cd478c851240fa4be57ed3a9a8e1a4ad28329f5570929973f74c80b07` |
| `sources.sha256` / `files` | `2249d71cc73733eaed6d359216d85f2dd259c54d9683dde2e662b606379bb7e9` / `511d6836fc698bac9162635d5876de3e1e54381e32f0b7b235994f76508b4828` |
| `archive-gui.py` / `parent-archive-gui.py` / `legacy-archive-gui.py` | `301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389` / `301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389` / `ccc2a4693ee296717049fbceb0c68ed275e8e8bd80a3982114185333e513515e` |
| `test-archive-gui.py` / `parent-test-archive-gui.py` / `legacy-test-archive-gui.py` | `6229b2f042c129ac48cca14ffab5731d6aa4567f9d223d770f6308758ba8979c` / `1dde893fe2dc69944245b5bd0254c1bca98af86ccea22d912c7547896f17e020` / `0bbc796199dbe42a3586e6ea0d3d03e7fb01abb4e85b73ce90cd3b5ae4b0b405` |
| R4-архив / sidecar | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| R5-архив / sidecar (candidate, parent, repeat) | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` / `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `archives.sha256` / `delta.log` | `ef693fd1c5d5de146de97a655c3c741a87006294ee4523879cbdb481ddcc9ef1` / `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `reference-stage.log` / `staged-stage.log` / `r5-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` / `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `reference-modules-before/after` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` / `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `staged-modules-before/after` и `r5-modules-before/after` | все четыре: `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `REPACK-reference.log` / `REPACK-parent.log` / `REPACK-candidate.log` / `REPACK-repeat.log` | `e7eda14e24d0271a0186d8c80cb2c1b288ba0fae86b6fcfb14492ca89ffc67a5` / `b098a08175f74cd5b5ce66d3c87e88db0414bd8deebb332abd7c8cf8a1aa369e` / `a51f0d9f878442b03e6d79757d5bd277e5ebc6c9420b0204da1250ca60512182` / `8460ed3337a47cfde6fd404058b27ccfc51448d0836fa24ca7f2e43deec71e5e` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `bced04f62031908da713b333c4865591ed978a5a83c424e1b8aafd171a276244` / `0aea3246ad13a996e093e48c1ceaeb6adf0d0c4814c6afa888bac01cd057f131` / `27643cc1576047f22fc17b141f201fd17c1e7f6c9f4ae8c3fb56b3ce0c30d32d` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
