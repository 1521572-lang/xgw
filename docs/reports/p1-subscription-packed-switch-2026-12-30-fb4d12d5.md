# ThinkCentre · P1 · Проверка двух подписок из архива R5 (итог: BLOCKED — новый тест обработчика не импортируется)

**Итог: BLOCKED.** Обработчик `release_archive_gui.py` с новым режимом `--subscription-switch`
работает: **LEGACY — 10 групп / 25 проверок, RELEASE — 18 групп / 35 проверок**, все группы
прошли, 21 уникальный ключ, 5 новых ключей, `ARCHIVE=PASS` (R5 `d2024c2c…`),
`MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_GUI=PASS`, побайтные сверки модулей и
`IMPORTS=INSTALLED_PREFIX` во всех 28 журналах. Qt-фазы прошли: **BASELINE 112/112,
BASELINE_STATE 12/12, BASELINE_X11 18/18, CONTROL 4/4 ожидаемых отказа,
PARENT_DASHBOARD 116/116, PARENT_X11 22/22, PANEL_STATE 12/12, X11 22/22, DASHBOARD 116/116,
SIDEBAR 44/44, WINDOW 2/2, PANEL 4/4**; приоры 116/12/22 совпали; 178 уникальных, X11 ⊆ 178,
128 прежних; `PARENT_HELPER` — **78/78**. Однако **`HELPER` завершился RC=2**: в
`tests/test_release_archive_gui.py:57` `SUBSCRIPTION_INPUT = SUBSCRIPTION_CHOICES + (…)`
стоит **до** определения `SUBSCRIPTION_CHOICES`; модуль не импортируется, собрано 0 тестов,
`HELPER` 83/83 и `COMBINED=261` не достигнуты, `contract-check` остановился на `steps`.
Причина — порядок определений в новом тесте кандидата; достаточно перенести
`SUBSCRIPTION_CHOICES` выше `SUBSCRIPTION_INPUT`. Рабочий шлюз и поставляемое дерево R4 не
менялись; гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`), образ не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-packed-switch-2026-12-30-fb4d12d5` |
| task_sha / task_sha256 | `d5fe78fae1138e118551c2d54e6ef5c34e5f5942` / `ac51d9defc8bc988401bf37809e02fc66a17ecbd2f338eb0e6abf6124e10c6a2` |
| candidate / candidate_sha | `fb4d12d58967dcf6493e89fd4b5f449cf20fc83b` / `fb4d12d58967dcf6493e89fd4b5f449cf20fc83b` |
| parent / reference | `858b4a122a075760a0de92cd6543b01a98bdb49e` / `d922e198b1f341eff357be49e0a46b0bc986be4d` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-packed-switch-20261230` / `dd8f20dbf143eb4d7ffe7445872b793c3710e8642bf44ace673b83d6bc983b35` |
| candidate_tar / parent_tar / reference_tar | `d278143c…` / `c52e26f8…` / `c6518066…` |
| files / gui / control.tar | `d396eb0e…` / `42f64410…` / `fc95fc4d…` |
| dashboard.py / old-dashboard.py (R4) / parent-dashboard.py | `326c07a3…` / `5a3223e2…` / `326c07a3…` |
| archive_gui.py / parent_archive_gui.py | `301d4284…` / `ccc2a469…` |
| test_archive_gui.py / parent_test_archive_gui.py | `1dde893f…` / `0bbc7961…` |
| archive_delta.py / gate.py | `4d9c61cd…` / `d1d42efb…` |
| prefix.py / pipeline.py | `abe6c420…` / `5b49c59c…` |
| prior_report_sha / MD / JSON | `a7888aee1994ca36e708b46e2bb47722a2ee0f94` / `f01315427d6204839119a8ab7314ff09d9bb8df720e94ea1ee1673b106a60fdc` / `8b43e9b329d80c3c8d73f5ae48bc167f04b07eb4e2ffe80971d456f8aae468fb` |
| R4 / R5 / sidecar | `d26f2038…` (2 232 428 Б) / `d2024c2c…` (2 233 002 Б) / `6cb70bbf…` |
| Время | `started_at_utc=2026-12-30T17:32:30Z`, VM `17:35:08–18:18:32Z`, гость `17:37:15–18:18:18Z`, `finished_at_utc=2026-12-30T18:22:39Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `fb4d12d5…`; изменены
  только `docs/helpers/release_archive_gui.py` (+30) и `tests/test_release_archive_gui.py`
  (+35/−10); поставляемое дерево R5 совпадает с принятым (`d2024c2c…`), поставка R4 не
  менялась (`delta` — 7 файлов R2→R4, `names` — 39); бандл, архивы и прежние отчёты
  (`a7888aee…`, `f4425849…`) сверены. Каталогов и путей в карточке A не переставляли.
- **INPUTS=PASS:** 31 вход — `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `d278143c…`,
  `parent.tar` `c52e26f8…`, `reference.tar` `c6518066…`, `control.tar` `fc95fc4d…`,
  `dashboard.py` `326c07a3…`, `old-dashboard.py` `5a3223e2…`, `parent-dashboard.py`
  `326c07a3…`, `prefix.py` `abe6c420…`, `pipeline.py`, `old-pipeline.py` `5b49c59c…`,
  `gui` `42f64410…`, `old-sidebar.py` `9714079c…`, `sidebar.py` `a835b2d5…`,
  `archive-delta.py` `4d9c61cd…`, `gate.py` `d1d42efb…`, `archive-gui.py` `301d4284…`,
  `parent-archive-gui.py` `ccc2a469…`, `test-archive-gui.py` `1dde893f…`,
  `parent-test-archive-gui.py` `0bbc7961…`, `files` `d396eb0e…`, `delta`, `names`,
  `prior.xml` `128b6204…`, `prior-PANEL_STATE.xml` `f28f2ed3…`, `prior-X11.xml`
  `c0b6dbbb…`; `sources.sha256`
  `4dbb26a2846ce551bcf6362d1da7ddbdbe15fb350a75e79a61638a104004bbae`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; оверлей, instance-id, KVM, 4 vCPU, 4096 МБ,
  `-nic none`, вход только для чтения, отдельный носитель результатов (260 МБ);
  `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; расхождений нет.

## Сборки, дельта, префиксы

- **REPACK:** R4 (`build-reference`) — `d26f2038…`, 2 232 428 Б, sidecar `cc11330e…`;
  R5 (`build-candidate`) — `d2024c2c…`, 2 233 002 Б, sidecar `6cb70bbf…`; `build-parent`
  и `build-repeat` побайтно совпали с R5; `MANIFEST=MATCH FILES=636`.
- **ARCHIVE_DELTA=PASS:** `MEMBERS=766 CHANGED=1` — только `vpn_ui/xgw/sidebar.py`;
  `delta.log` `848dd8d5…`.
- **PREFIX=PASS:** `reference` (R4), `accepted` (R5 + тест родителя), `r5` (R5 + новый
  тест); у всех `PREFIX=PASS`, `MANIFEST=MATCH FILES=636`, `IMPORTS=PREFIX`; модули
  до/после совпали: `reference` `56561630…` (sidebar `9714079c…`), `accepted` и `r5`
  `2a8c3c4d…` (sidebar `a835b2d5…`); `accepted == r5` побайтно.

## Фазы

| Фаза | Результат | Итог |
| --- | --- | --- |
| BASELINE | 112 passed (263,48 с) | PASS |
| BASELINE_STATE | 12 passed (90,61 с) | PASS |
| BASELINE_X11 | 18 passed (146,98 с) | PASS |
| CONTROL | 4 failed, 112 deselected (11,98 с): `missing second subscription button` | PASS (ожидаемо) |
| PARENT_DASHBOARD | 116 passed (268,10 с) | PASS |
| PARENT_X11 | 22 passed (124,44 с) | PASS |
| PARENT_HELPER | **78 passed** (11,43 с) | PASS |
| **HELPER** | **1 error, 0 collected** (1,54 с): `NameError: SUBSCRIPTION_CHOICES` line 57 | **FAIL** |
| LEGACY | 10 групп / 25 проверок, все PASS | PASS |
| RELEASE | 18 групп / 35 проверок, все PASS | PASS |
| PANEL_STATE | 12 passed (87,15 с) | PASS |
| X11 | 22 passed (144,52 с) | PASS |
| DASHBOARD | 116 passed (269,68 с) | PASS |
| SIDEBAR | 44 passed (15,00 с) | PASS |
| WINDOW | 2 passed (12,80 с) | PASS |
| PANEL | 4 passed (15,68 с) | PASS |

- `steps.log`: все фазы `RC=0`, кроме `CONTROL RC=1` (ожидаемо) и **`HELPER RC=2`**;
  `C_RC=1`. `contract-check.log` пуст — проверка остановилась на сверке `steps.log`.
- **Первая ошибка:** `tests/test_release_archive_gui.py:57` в `HELPER`:
  `SUBSCRIPTION_INPUT = SUBSCRIPTION_CHOICES + (…)` → `NameError: name
  'SUBSCRIPTION_CHOICES' is not defined` (константа объявлена ниже, строки 64–70).
  Пробел в порядке определений в новом тесте; сам обработчик работает (LEGACY/RELEASE).
- **Проверено вручную (после остановки контракта):** `PARENT_DASHBOARD == DASHBOARD` (116),
  `PARENT_X11 == X11` (22), `PANEL_STATE == BASELINE_STATE` (12), `X11 == BASELINE_X11 ∪
  added` (18+4), `X11 − PANEL_STATE = 10` (6 picker + 4 switches, все в `DASHBOARD`),
  `BASELINE ∪ PANEL ∪ BASELINE_STATE = 128`, уникальных `DASHBOARD ∪ PANEL ∪ PANEL_STATE ∪
  SIDEBAR ∪ WINDOW = 178`, `X11 ⊆ 178`, приоры совпали (116/12/22), `CONTROL` — 4 отказа
  `missing second subscription button`.
- **Архивный обработчик:** в каждом из 28 журналов `IMPORTS=INSTALLED_PREFIX`, в обеих
  сводках `ARCHIVE=PASS SHA256=d2024c2c…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`,
  `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_CATALOG_BYTES=MATCH`,
  `PACKED_SUBSCRIPTION_BYTES=MATCH`, `PACKED_GUI=PASS`. `LEGACY` (10 групп, 25) — подмножество
  `RELEASE` (18 групп, 35) с равными ключами; X11-группы равны offscreen; новых ключей 5:
  `test_other_subscription_switches_without_opening_popup[mouse|keyboard]`,
  `test_other_subscription_tracks_identity_across_refresh`,
  `test_other_subscription_fits_and_keeps_literal_name`,
  `test_subscription_directory_distinguishes_mobile_only_from_hidden`; все входят в
  `DASHBOARD`; различных ключей 21. `PACKED=PASS LEGACY=25 SWITCH=35 DISTINCT=21 EXTRA=5
  BACKENDS=2` подтверждено по файлам (сама строка контракта не напечатана из-за остановки).
- **`packed.sha256`:** карточка C не дошла до его создания; эквивалент, вычисленный по 28
  XML и 28 журналам (`legacy/*` затем `release/*`), —
  `4c1b609a999fe272474316430e6297e5b1b685ae3080252c72501a28cf56b314`; агрегат всех 64
  файлов архива — `64c217f9cf1c6a061623eb9baaac6a60d82f6e3b483423e1792f884c6593c1a1`.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов, новый instance-id; `C_RC=1`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=2604`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; образ
  `56c6af44…` не изменён. XML и журналы сохранены приватно; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS` (R4 `d26f2038…`, R5 `d2024c2c…`, parent/repeat совпали),
`PREFIX=PASS` (три префикса), `IMPORTS=PREFIX`, `ARCHIVE_DELTA=PASS` (766/1),
`BASELINE=PASS` 112/112, `BASELINE_STATE=PASS` 12/12, `BASELINE_X11=PASS` 18/18,
`CONTROL=PASS` 4/4, `PARENT_DASHBOARD=PASS` 116/116, `PARENT_X11=PASS` 22/22,
`PARENT_HELPER=PASS` 78/78, **`HELPER=FAIL`** (ошибка сбора, 0/83),
`LEGACY=PASS` 10/25, `RELEASE=PASS` 18/35, `PANEL_STATE=PASS` 12/12, `X11=PASS` 22/22,
`DASHBOARD=PASS` 116/116, `SIDEBAR=PASS` 44/44, `WINDOW=PASS` 2/2, `PANEL=PASS` 4/4,
`PRIOR_XML=PASS` 116/116, `PRIOR_PANEL_STATE=PASS` 12/12, `PRIOR_X11=PASS` 22/22,
**`CONTRACT=FAIL`** (останов на `steps`), `SHUTDOWN=PASS`, **`OVERALL=BLOCKED`**.
Обработчик архива R5 с `--subscription-switch` и все Qt-сценарии работают; для завершения
нужно перенести `SUBSCRIPTION_CHOICES` выше `SUBSCRIPTION_INPUT` в
`tests/test_release_archive_gui.py` и повторить прогон для `HELPER` 83/83 и
`COMBINED=261`. Рабочий шлюз не менялся: `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

## Обычные JUnit и журналы (14 фаз; полные SHA-256)

| Группа/фаза | JUnit XML SHA-256 | Журнал SHA-256 |
| --- | --- | --- |
| BASELINE | `15fd787994d8d39b7caef199148f8b3d76113eb3372a734098c520a5ae021ae0` | `ce3cfff820696803313f9ad0eae5bc7e2a921e948a6c4594b8d4a908319e009c` |
| BASELINE_STATE | `79dc752ac74c90ac0263b48490a7ab895f0d8ddfcba4200684174abecacebd51` | `b0989bf02b0362a5a096c32c8f732dea69ad5a9db507709c71115be649cc8573` |
| BASELINE_X11 | `9d5957831383a0720cbd3e876e8622b6c0a4d7bd9f0625eddf4a0c66572a1dd5` | `9ee6bd47eab441fce01d0d4f30de87b1443278d301114176f9f7404582eda2bf` |
| CONTROL | `971f47e7e5baec1e5b0a4b092d524c55eeca452cced5b21ebac0044786e70511` | `e764767c00b41dbfc19f1983e9099ab826b268b7dea9de954eefdac508004f40` |
| PARENT_DASHBOARD | `f3a7f65e90ceb5fabf891cf3b72a5df9aaa8f5eab4a3d4509ff43cdf291d6333` | `652fba5f34858129e5249cb17e6f63378aa78740d282dbeb5042eb0f4f90c99d` |
| PARENT_X11 | `e7a169409300591bb3a67160aa71d496d45a88e857a35abe55b3229ddf093b62` | `ac94496a8ac6cc8e9b3e6cb2451da70aea1da9eea3bee8bdeb3663bf0170c3ed` |
| PARENT_HELPER | `2b5046915f849fb69b3642a1200b59149c615a1b25552d8b00779a1a1e74382c` | `7976ad3a07e3c6fcca277a77867e2ef2da91954db517750d53012f5b15c8f993` |
| HELPER | `1274112be5e5f7ff37b4bc5143469eccf178dc09ea93933676ba19d70d2f0f42` | `86fbc2192dfe62e891d7ae3286d44f54acba66a340721260c1110cda46a52fd0` |
| PANEL_STATE | `b1bfcdceaa60c0b76347917ecd0eeded66e26e0d59959ad7f907ac9f577a60de` | `e4e88acbe00d204de939247cf7ef7ac0510b2d29e9459ad6e351e6f080c5504f` |
| X11 | `0e863970d7afba21ccef2d550d92e3e981790526be0ac8c3ac7ad6b51c4c5bbb` | `6049d58f3a524854799839cebdc5bba838f6620293b6e79156d2912b5d9ec03f` |
| DASHBOARD | `6fe34b9a057ef41dcd00c3676ffcb52d8f761b0bb1058c993923c77531aa18e2` | `5017b588d51bae38ee622e6da490fd751de0eeac0c085d23c3e5061e5d5b0bed` |
| SIDEBAR | `5d23b4847014488ff426119cadfb15bf4233e0ac05b293de046401e69195519b` | `8b98a436e127b113b07c6e7082b2a79996857a7c8f2ade6d562d674a5a9f181b` |
| WINDOW | `d81422479cfd3bd2377cf2dff362c49438aa644dbcebc1467b3352e4b37290b3` | `917abd1d4761e613104f7536f0709590aa0fe568cdd38e997f7c2951930900a1` |
| PANEL | `04db8bbf08eefb065475650d2861af46946b4fa6550d6e52cc4d8a3f72acb62e` | `4985dc8ccbddf4b9d0a356af13fe128bd19a15a738ac0df558c1590d00e914e1` |

## Архив: LEGACY (10 групп, 25 проверок)

| Группа/фаза | JUnit XML SHA-256 | Журнал SHA-256 |
| --- | --- | --- |
| PACKED_DEGRADED | `9ec38d3514988f741dcb5c0827916aba929f3bea016887e29ba3a7d5b617cea2` | `d56ba4bf4c96c8f4b5e3bbcae115a241d262715df669a9aeec40d34bbf34bf11` |
| PACKED_MOUSE_HANDOFF | `17042ae32e33c167d4654b463872fb8b25f2b1d87b34b7d559731e6b4911d480` | `b780dd8d968659632fdc9c0f92fab652bf4cfd61933e1c31cc34a3199945800e` |
| PACKED_SUBSCRIPTION_COUNT | `6c66b8fbf9382ecb9310d431220c8327a89be3fa787dfc6be06412a8f73177b3` | `8e577593f0b59d18d4eedf0a31c70488bd01df5db1c14094e3b555120c4bbb9b` |
| PACKED_SUBSCRIPTION_MAP | `a5744e54ba31f7b6f053bbd51b1a789ff810bcad55c047e2de34cae8923b943b` | `6e496dea4c9bd9fd0432c6ea6688b2ae1174f814b736e6efca89096780863804` |
| PACKED_SUBSCRIPTION_PICKER | `e417ebe2680c84f2b73df9b8f2be516a5fb1785ab64be38fd570894d47ddae05` | `d83f51c5d4185d6cb8859c3aafa34b05f4f1f3e9a0760ddb649fdc118a51df2c` |
| PACKED_SUBSCRIPTION_INPUT | `c4dcbe6f22e40ae50ded16ff963da3a7c62883aafd3a3cd52bbc40c16ff4c484` | `91fc6457b75de12f56412d90444e316f9643e92f78b55a55889dbe23b97ebb26` |
| PACKED_SUBSCRIPTION_COUNT_X11 | `df0e825e80bf28f70431574a6575ba2dbe573ecb21914fb2ed7f9463c46c3b8f` | `e1ab5388d7f3ac389a65f67ae02380e4358cce485a96c19cc6c54adfd0595513` |
| PACKED_SUBSCRIPTION_MAP_X11 | `c2f9a970b850badf5e58ee85cbbedaeaf079a31d51bc50b84ad9d5922c892385` | `f713fbcdbbf7a8e41f6d0abbbf83d3b716ba459a8342dba0228c5e287ecb7d35` |
| PACKED_SUBSCRIPTION_PICKER_X11 | `92d731f6ec112b593c57bb7a1dd176f7baf75065d4a52521a0e4a699dc9defbe` | `8630a09a39755d598b733c38d925fc2adc1a00f9c9239926b2bdecabcfc269af` |
| PACKED_SUBSCRIPTION_INPUT_X11 | `87bb53f3f0d3bd63470593dbb63975b1360185dc487ff7c6ecc8f548c342a778` | `2cf8e82c9fa2c0327755f7b2a0c2d9f231698e1a5d68e5c3f5ddcd1680134426` |

## Архив: RELEASE (18 групп, 35 проверок)

| Группа/фаза | JUnit XML SHA-256 | Журнал SHA-256 |
| --- | --- | --- |
| PACKED_DEGRADED | `671b14e04a99a33796df25cad1641255fffef65876ea4303a8de5817013a7490` | `d358b6bc891e56228dc4d1390031e22845df829541a501870cb8f9aa5768f90b` |
| PACKED_MOUSE_HANDOFF | `49bd8a3460f06789bb9fb5e972e98f95f52899b530149071548d134b62ee792c` | `b9f2705a205c4c7eecb14dd16722a517aaa4f0e7fed6aa069dc0fa4ebab509f2` |
| PACKED_SUBSCRIPTION_COUNT | `b8abeec98d671c0abd67da055fee3366ed7846412b5b96f270606fe1a3c4fdc0` | `dcd73ade545325c7895b33294f148f3bf587ffd21d7a6f7e860924d25b75ced6` |
| PACKED_SUBSCRIPTION_MAP | `ea12d42903f2453c13210efff1affa9272216d23c4a6926c97203703363d7d50` | `7fb217bcc270c936d4210699e8dca6d4365923e368f6ca63590b2833a3eeba99` |
| PACKED_SUBSCRIPTION_PICKER | `2c4e72285aee260ba505b87934a0868e008edc775a5cb2535fbccfed9d478666` | `ce6ab11154f06fb7b9076a5743cb63520eb77d417cd6af08f27ae7ac264be57b` |
| PACKED_SUBSCRIPTION_INPUT | `2e21a00735cea0bfe8503b8ba9228ad75062159a0d25feacd92d5975acd1d93a` | `beb5bc08950d40c1dcdbbe62f46fd79d5568745721d704051d92c1f465e2057c` |
| PACKED_SUBSCRIPTION_SWITCH | `6e4421ddbd0c02c4f77eb940a373df869278f217a70d6c44812ec92ea84f8cd8` | `b3e611c6d72a1de85abc0dbd216dae1ef15b6b220e5dbe4d347274bbdcd70cc1` |
| PACKED_SUBSCRIPTION_IDENTITY | `1984ac2185fde7e6a96c21242bc7506c81130dcc6fbb8a48ad4adeaa7406ee43` | `c93f5031f254a38a493aa026f669cf07dc3dca6143379407939132de7fcade6a` |
| PACKED_SUBSCRIPTION_NAME | `e27ef0a95dcd3eb6c4fca60aa31bcc1e710cf9bc87e2d41744105984f0ea1b22` | `b0d837924616673469c11f55c45b75a22228eab15f86dae9a6fa3de8a8fb2b25` |
| PACKED_SUBSCRIPTION_DIRECTORY | `c093c9315d211a65dea5515594b31798d680836b59b5415907444abda14820b4` | `e02728d1bed18d11abb85013deb0f88ab8c5dc63ab859190b82d8b62e2017d57` |
| PACKED_SUBSCRIPTION_COUNT_X11 | `9ed6de3682d79b1a4bdbd2125ecbd49daa7dae182b606b21c0bc4caee74bad8c` | `560e782f5708f894ffb182c1cb7a9776ea8acc5cc1583f87a67aa2de9173f4a2` |
| PACKED_SUBSCRIPTION_MAP_X11 | `b7134c0f98024dc1c41046034845561b01bbd59e60b99d969125e8b51386c072` | `dbccc7d137cc83e53ca06bad4f371c1ecefb29b56631a25a47b9438a83499c1f` |
| PACKED_SUBSCRIPTION_PICKER_X11 | `c4bed136eacb66c94e57c48a4fd765ac684d0f95ef03e598f20ce09115ce3e11` | `c6211a3b78ccbcc3d8a7880f706aa367bad701e36f50036d4a537ea57703421e` |
| PACKED_SUBSCRIPTION_INPUT_X11 | `c61e567eb51d894ec0db347da987edd24b93509649957841d4de84b63f273ea3` | `bbd8230b55aac025a615a134784ee0afd4dd26927ceeb80b01e9f0dd72ec4f81` |
| PACKED_SUBSCRIPTION_SWITCH_X11 | `f38a2986a9452bf8f435fa83c5d27ae642486216141d7d46cffa4711781c3335` | `dbee418b7120451eab64be91f54d7e39732e710ba86f791e917e7dbc3273fce0` |
| PACKED_SUBSCRIPTION_IDENTITY_X11 | `8f4c963962f22492882c72f5f4947097785f55ee44a937f5ce95e534c71207e2` | `86526e15d02794c34e468df53174ae3e7bc14f563f0f0853e1c9598eb997f0ce` |
| PACKED_SUBSCRIPTION_NAME_X11 | `37436f451b4709439a3bb4704cf2fba24a7883739749af1c4a96d301dc8e778a` | `2975962eed5b62a283ff29db5aa417e8c291aaa3c9f2d437f5d9b69461e97368` |
| PACKED_SUBSCRIPTION_DIRECTORY_X11 | `6ad9988d7fb9dd64cc98e69c8340f33b1dc1bc163922ffa01550d05f3972a9cc` | `269a08c4eed3646a482dbefd3234b53923f8bba37e0f82da74f1341fcee9b36b` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `steps.log` | `a7eb6c19052db087775a293eb0b27a19e213bd48548c79d56752786fe4b43c2c` |
| `contract-check.log` (пуст) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `C.log` | `2472be9659da2bce92157aa59239895d4584913040aa42a954e8d0a4b8454e40` |
| `sources.sha256` / `files` | `4dbb26a2846ce551bcf6362d1da7ddbdbe15fb350a75e79a61638a104004bbae` / `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| `archive-gui.py` / `parent-archive-gui.py` / `test-archive-gui.py` / `parent-test-archive-gui.py` | `301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389` / `ccc2a4693ee296717049fbceb0c68ed275e8e8bd80a3982114185333e513515e` / `1dde893fe2dc69944245b5bd0254c1bca98af86ccea22d912c7547896f17e020` / `0bbc796199dbe42a3586e6ea0d3d03e7fb01abb4e85b73ce90cd3b5ae4b0b405` |
| R4-архив / sidecar | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| R5-архив / sidecar (candidate, parent, repeat) | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` / `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `archives.sha256` / `delta.log` | `858c13748c2a0820c831ff7fb3be32db3f22c34a4531d2f145603648c70e1730` / `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `reference-stage.log` / `accepted-stage.log` / `r5-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` / `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `reference-modules-before/after` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` / `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `accepted-modules-before/after` и `r5-modules-before/after` | все четыре: `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `REPACK-reference.log` / `REPACK-parent.log` / `REPACK-candidate.log` / `REPACK-repeat.log` | `50bfb82f902223070c193d867b3a20877dc385cf7af968937e79c0f199443a3a` / `a7663ea88c92f1e7f7efa19bd0780805d9fe165a71982f7e3e055fce778d868a` / `b111e766f22308d75bf563bceb974a6a751f57300f24a2ccc2fe5dfe96a3cff5` / `bd5ae8d985e5dd5e992aa8fc6f4d4c6051dc9ed60ccc5876533cef8e7af48596` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `970825ddc476954439f0a6bdf50698fb5c44d226ec13d5accc10364c6e724773` / `942c15eaab33bc5bd4e0705f011088b55eb1b77f02ce37da072c35db5c2742ab` / `495621869597c330aff23c9ecb39e71bd01c456d7d828f86962c1f9dce0a9fcc` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `packed.sha256` (файл отсутствует; вычисленный эквивалент) | `4c1b609a999fe272474316430e6297e5b1b685ae3080252c72501a28cf56b314` |
| Агрегат 64 файлов архива (28 XML + 28 журналов) | `64c217f9cf1c6a061623eb9baaac6a60d82f6e3b483423e1792f884c6593c1a1` |
