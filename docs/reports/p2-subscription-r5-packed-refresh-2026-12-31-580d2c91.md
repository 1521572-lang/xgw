# ThinkCentre · P2 · Проверка обновления списка подписок из Linux-архива R5 (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM на одном архиве R5 сравнены
`--subscription-switch` на родителе и новый `--subscription-refresh` на кандидате.
Тесты помощника: **PARENT_HELPER 83/83**, **HELPER 88/88** (+5 ключей только
`subscription-refresh`), **PRIOR_HELPER 83/83**. Упакованные проверки: **SWITCH 18 групп /
35 проверок**, **REFRESH 22 группы / 75 проверок**; 35 прежних проверок полностью совпали,
добавлены 40 запусков по 20 новым ключам в двух режимах; уникальных **21 → 41** (+20),
вместе с 88 тестами помощника — **129**. В обоих режимах по **8 `popup_choice`** и
**6 `popup_retry`** (свойства совпали с предыдущим отчётом Qt и прежними XML; 41 ключ
DASHBOARD и 30 X11). `PACKED_GUI=PASS`, `PREFIX=PASS`, `MANIFEST=MATCH FILES=636`,
`ARCHIVE=PASS SHA256=d2024c2c…`, `IMPORTS=INSTALLED_PREFIX` во всех 40 журналах;
`PACKED_SIDEBAR_BYTES`, `PACKED_CATALOG_BYTES`, `PACKED_SUBSCRIPTION_BYTES` = MATCH.
`CONTRACT=PASS HELPERS=88 PACKED=41 UNIQUE=129`. `DELTA_R4` 766/1; `SHUTDOWN=PASS`
(`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз не затронут; 0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-r5-packed-refresh-2026-12-31-580d2c91` |
| task_sha / task_sha256 | `f31102d1620a42b549df7c77ea555fe0d634d6da` / `95d4182e35da599514cb4fa85dd0527d3684ac8f8927362f55f8b2ee0155c256` |
| candidate / candidate_sha | `580d2c91702bb183476f72d3f76bd6e6aa898004` / `580d2c91702bb183476f72d3f76bd6e6aa898004` |
| parent | `68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-packed-refresh-20261231` / `f302062210969f1e7d6e6a5082267cfc905d12f3ac11623a0922233b2908b3cf` |
| candidate_tar / parent_tar / files | `88e81547…` / `426eeab4…` / `d396eb0e…` |
| archive_gui / parent_archive_gui | `6ba17b71…` / `301d4284…` |
| helper_tests / parent_helper_tests | `c53ebdf8…` / `6229b2f0…` |
| dashboard / stage / exporter | `fbdf8067…` / `baa2f230…` / `644126c0…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior Qt report (MD/JSON) | `71aed928d0405fd816f6ff19c0916f2026f22dd8` / `bdf8085d…` / `073595b9…` |
| prior GUI report | `67477abbeb553bc166d58e08dad152ed45578ed8` |
| prior Qt XML DASHBOARD / X11 | `bf1d2cb6…` / `dcf75210…` |
| prior HELPER.xml | `36477ae781273e9da373d00e8140b34d1e2d74c4197b86b170325c07386246a9` |
| ancestry.txt SHA-256 | `7ea72b61e7e981764804a287ae1cd50eda1a47aa47387e7b0e0348c6a9051af9` |
| Время | `started_at_utc=2026-12-31T08:42:30Z`, VM `09:04:22–09:22:46Z` (1104 с), гость `09:06:34–09:22:33Z`, `finished_at_utc=2026-12-31T09:26:46Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `580d2c91…`; от цели `0←132`, от R2-основы — `0←72`; бандл `f3020622…` проверен, один
  head, родитель подтверждён. Изменены `docs/helpers/release_archive_gui.py`
  (`301d4284…` → `6ba17b71…`) и `tests/test_release_archive_gui.py`
  (`6229b2f0…` → `c53ebdf8…`); `test_vpn_ui_dashboard.py`, `conftest.py`, фикстуры,
  `gui_dashboard_prefix.py` (`baa2f230…`), `acceptance_test_gate.py` и поставка R5 не
  менялись; `delta` 7, `delta4` 1, `names` 39.
- **ANCESTRY=PASS:** `retry dcdaabed… 130 70`; `import 68413ab0… 131 71`;
  `packed 580d2c91… 132 72` (SHA-256 `7ea72b61…`).
- **INPUTS=PASS:** `sources.sha256` — **12 строк**, всего файлов с ним **13**; SHA-256
  `ec474c9193a08c6d67f585c6e49b82445641046a54147937990981f1c0ab1015`. Входы:
  `candidate.tar` `88e81547…`, `parent.tar` `426eeab4…`, `candidate.tar.gz` `d2024c2c…`,
  `candidate.sha256` `6cb70bbf…`, `reference.tar.gz` `d26f2038…`, `reference.sha256`
  `cc11330e…1599`, `delta`, `delta4`, `names`, `prior-DASHBOARD.xml` `bf1d2cb6…`,
  `prior-X11.xml` `dcf75210…`, `prior-HELPER.xml` `36477ae7…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| PARENT_HELPER | **83 passed** (14,78 с) | 0 |
| HELPER | **88 passed** (11,74 с) | 0 |
| SWITCH (`--subscription-switch`, родитель) | **18 групп / 35 проверок**, `PACKED_GUI=PASS` | 0 |
| REFRESH (`--subscription-refresh`, кандидат) | **22 группы / 75 проверок**, `PACKED_GUI=PASS` | 0 |

- `steps.log`: все четыре фазы `RC=0`; `PRIOR_HELPER=PASS 83/83`; 5 добавленных ключей
  помощника относятся только к `subscription-refresh`:
  `test_gui_rehearsals_check_installed_modules[subscription-refresh-False-0-0]`,
  `[subscription-refresh-True-0-0]`, `[subscription-refresh-True-0-None]`,
  `[subscription-refresh-True-1-1]`, `[subscription-refresh-True-77-77]`.
- В каждом из 40 журналов групп — `IMPORTS=INSTALLED_PREFIX`; оба режима проверяют
  `PREFIX=PASS`, `MANIFEST=MATCH FILES=636`, `ARCHIVE=PASS SHA256=d2024c2c…`,
  `PACKED_SIDEBAR_BYTES/CATALOG/SUBSCRIPTION=MATCH` и `PACKED_GUI=PASS`.
- **Группы SWITCH (18, 35):** `DEGRADED` 4, `MOUSE_HANDOFF` 3, `SUBSCRIPTION_COUNT` 1,
  `SUBSCRIPTION_MAP` 1, `SUBSCRIPTION_PICKER` 1, `SUBSCRIPTION_INPUT` 6,
  `SUBSCRIPTION_SWITCH` 2, `SUBSCRIPTION_IDENTITY` 1, `SUBSCRIPTION_NAME` 1,
  `SUBSCRIPTION_DIRECTORY` 1 и те же X11-группы: 1, 1, 1, 6, 2, 1, 1, 1.
- **Группы REFRESH (22, 75):** все 18 групп SWITCH (35) + `SUBSCRIPTION_PRESS` 12,
  `SUBSCRIPTION_POPUP` 8, `SUBSCRIPTION_PRESS_X11` 12, `SUBSCRIPTION_POPUP_X11` 8.
- **Сравнение:** 35 ключей SWITCH входят в 75 REFRESH; новые 4 группы и **40 запусков**
  (20 ключей × 2 backend); уникальных **21 → 41** (`EXTRA=20 BACKENDS=2`), с 88 тестами
  помощника — **129**; ключи помощника не пересекаются с упакованными.
- **Прежние XML:** `PRIOR_HELPER` 83/83; `PRIOR_DASHBOARD=MATCH KEYS=41 CHOICES=8 RETRIES=6`
  (41 из 136 — все ключи, входящие в REFRESH); `PRIOR_X11=MATCH KEYS=30 CHOICES=8
  RETRIES=6` (30 из 42). Прежние SHA-256: helper `36477ae7…`, DASHBOARD `bf1d2cb6…`, X11
  `dcf75210…`; текущие XML — в `packed.sha256`.

## POPUP/RETRY в REFRESH (JUnit VM; одинаково для DASHBOARD и X11)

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

- `details` — `sub:backup` подтверждается, popup закрыт, поиск очищен, без повтора.
- `reorder` — отмена (`[]`, fault open, `sub:primary`, `NL`, row/index 1), затем
  `popup_retry` выбирает `sub:backup` (row/index 0, поиск очищен, popup закрыт).
- `replacement` — отмена (`[]`, `sub:primary`, `NL`, row/index 0), затем `popup_retry`
  выбирает `sub:new` (row/index 1).
- `hidden` — отмена (`[]`, `sub:primary`, `NL`, row/index 0), затем после восстановления
  `popup_retry` выбирает `sub:backup` (row/index 1).
- В каждом режиме 8 выборов, 6 отмен, 6 успешных повторов, 0 POST; поведение совпало с
  прошлым отчётом (`71aed928…`).
- **PRESS:** 12 ключей (6 ситуаций × 2 способа) в DASHBOARD и X11 — все passed в REFRESH;
  в SWITCH их нет.

## Локальная поправка и SHUTDOWN

- **Локальная поправка:** D читал `out/SWITCH.log` и `out/REFRESH.log` до того, как хвост D
  копировал их из `pin`; первый прогон прошёл все фазы с `RC=0`, но контракт остановился на
  `FileNotFoundError: .../SWITCH.log`. Локально добавлено копирование `SWITCH.log` и
  `REFRESH.log` в `out` перед контрактом (тесты, помощник и пины не менялись); контракт
  подтверждён на первом прогоне, затем выполнен полный чистый повтор: `C_RC=0`,
  `contract-check.log` заполнен. Первый прогон сохранён (`vm-serial-run1.log`,
  `artifacts/guest-run1`).
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1104`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5PACK_INNER_RC=0`,
  `R5PACK_END_UTC=09:22:33Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб/nspawn/установки
  на шлюзе. Рабочий шлюз остаётся на R2: `DIRECTORY=NOT_RECHECKED`,
  `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
  `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
  `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
  `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (130/70, 131/71, 132/72),
`INPUTS=PASS` (12 строк, 13 файлов), `ENVIRONMENT=PASS`, `DELTA_R4=PASS`,
`PARENT_HELPER=PASS` 83/83, `HELPER=PASS` 88/88 (+5), `PRIOR_HELPER=PASS` 83/83,
`SWITCH=PASS` (18/35), `REFRESH=PASS` (22/75), `PRIOR_DASHBOARD=PASS` (41 ключ),
`PRIOR_X11=PASS` (30 ключей), `PACKED=PASS` (`DISTINCT=41 EXTRA=20 BACKENDS=2`),
`CONTRACT=PASS` (`HELPERS=88 PACKED=41 UNIQUE=129`), `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
Новый режим `--subscription-refresh` расширяет проверку архива с 35 до 75 проверок, сохраняя
все 35 прежних и добавляя 40 запусков для 12 сценариев кнопки, 8 сценариев открытого списка
и 6 повторов в каждом из двух backend; свойства выбора совпали с прежним отчётом Qt.
Установка R5 на рабочий шлюз требует отдельного решения владельца, новой строгой проверки и
свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `88e815477585015b68e14274177d79cf87ef36bdb7f9bab418a5b0b7664ab92b` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `426eeab45e059835e60e020fc23a616277d5338c4ee13f1830dfdcbe6ed95774` |
| `prior-DASHBOARD.xml` | `bf1d2cb6c5854cb528440657e6c8d2c87c33b61b285d2b79a4ae53d316fd43da` |
| `prior-HELPER.xml` | `36477ae781273e9da373d00e8140b34d1e2d74c4197b86b170325c07386246a9` |
| `prior-X11.xml` | `dcf75210c8817e917bb12998880c01f413963cbc0854ea21aec67c4be4bb62b2` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 11 верхних выходов (SHA256SUMS, SHA-256 `d46077ba…`)

| Файл | SHA-256 |
| --- | --- |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `steps.log` | `f09670175fc7cf0b6e8b2c7d894ffa03a88aea8b50a1bef9a0d98d367d28ddce` |
| `contract-check.log` | `d5995af90da5e21927314ad89919521eb698d907823c307cbb2c791dbb1b1427` |
| `PARENT_HELPER.xml` | `77ca346e5b4b9d56383130e66b4558ee2535f922e8574da428a8f28d8b63ab51` |
| `PARENT_HELPER.log` | `76f09650fa4e0d34b1978c7b6d9bb5aacea40aab090fdf1520487ee18a0d9a76` |
| `HELPER.xml` | `94c3ebc7bc9a870c91819de4582cd7d444cf109f42095d76390bf6ef5d66c633` |
| `HELPER.log` | `6f97cbf47b7343b1bd00ff65aa53214dd5c791e22ac53e894a7e94b82edc9244` |
| `SWITCH.log` | `2203e320183fe02bef18cfd33c25ea0f7872d2dd70ce825537263c1d678b2513` |
| `REFRESH.log` | `7edac1e0a0dfbc32cbb0662c8060e862a898a0c89ed4ac36df54fad6dac88de8` |
| `packed.sha256` | `de7aa06f0532333a6fb083a38d6a1e4578795223077d87979ffbfe6233733616` |

## 80 вложенных файлов (packed.sha256, SHA-256 `de7aa06f…`)

| Файл | SHA-256 |
| --- | --- |
| `switch/PACKED_DEGRADED.xml` | `d5d83e7c3478eeba904b4add1d5afe4144ba02b3fb2d6c9da32dbed577537df5` |
| `switch/PACKED_MOUSE_HANDOFF.xml` | `bc7d81d604259ce864e2e07dfccdc145169423f809bc5eb0647220a9d3309acb` |
| `switch/PACKED_SUBSCRIPTION_COUNT.xml` | `072fe5c9beae474fa49eb2a0530f467db50e3023134fba6b5cf4116686d4a62e` |
| `switch/PACKED_SUBSCRIPTION_COUNT_X11.xml` | `7b401f84dd1e84fcfeecf8151948830b3a7a7e9eff2499f84b8dc8e6b9c1da26` |
| `switch/PACKED_SUBSCRIPTION_DIRECTORY.xml` | `d2a3dadaaf6918f0d7cc6871121c2f7fcdfc17d739a10d41858372168e01c3dd` |
| `switch/PACKED_SUBSCRIPTION_DIRECTORY_X11.xml` | `f12c62ddba1d42c63f8473f33adca0b2c56da6c4a26297ae56dc3404649690e4` |
| `switch/PACKED_SUBSCRIPTION_IDENTITY.xml` | `7ab16e84ad58497aa531f1759b63f92054bf731223feaae0291cfdef03100d9b` |
| `switch/PACKED_SUBSCRIPTION_IDENTITY_X11.xml` | `5d208dfe4189441bc6d71921f75c26f16b88e403010fdb54cba611da35dc00ca` |
| `switch/PACKED_SUBSCRIPTION_INPUT.xml` | `89e7c148d854ed7584bc2153a378e0b42a3b834c5914a57e8610c478d387ca1e` |
| `switch/PACKED_SUBSCRIPTION_INPUT_X11.xml` | `3fb1f88bc577bb241ece47dcbddef7972b0709f86983ed163baafc963574483e` |
| `switch/PACKED_SUBSCRIPTION_MAP.xml` | `0ea767d15dbb36a2fdd97945ca6adba438efd84cb824567179bab593d9c3dac9` |
| `switch/PACKED_SUBSCRIPTION_MAP_X11.xml` | `f66526621b21a6a9cfa75886e2d700840b6526290bd3c9faf3827d65400a1a21` |
| `switch/PACKED_SUBSCRIPTION_NAME.xml` | `1313066176142448c3e89509abfde7b2d73ccaeab4f0250f5142fc2601df2256` |
| `switch/PACKED_SUBSCRIPTION_NAME_X11.xml` | `65a1cd58fc9dae26c136de9fefdb10e3817f92cd10026dd8dd55ac92f1031b0b` |
| `switch/PACKED_SUBSCRIPTION_PICKER.xml` | `e9210fa3add207ce2171a2bc3f2366f5d7820c27abf505d1b2ae902559d19fb7` |
| `switch/PACKED_SUBSCRIPTION_PICKER_X11.xml` | `7d46f9c53567685bb3b997b24f037b449b99cadeb58e397017e03b05b6832b92` |
| `switch/PACKED_SUBSCRIPTION_SWITCH.xml` | `f0ad1102e58d55d7ee0cf20c86d3b15dbee63b2a18ede8f1c482ba55a5e9a750` |
| `switch/PACKED_SUBSCRIPTION_SWITCH_X11.xml` | `84512566d703e5b38aec42279097ba413a8543e3accac7a646a0707e3246d9b5` |
| `switch/PACKED_DEGRADED.log` | `68cecae88e2375ea1f8a38a9027a28ae58a8f11a6fbbf5509e614eb1a7e6745f` |
| `switch/PACKED_MOUSE_HANDOFF.log` | `238e21e16650d6c83074e9d082b2a8b3abeeff6799001d320fa582d7ef95b0cd` |
| `switch/PACKED_SUBSCRIPTION_COUNT.log` | `bd3b6ad4126f1a60d47e3e775bac1bbd7e18ce4aac87a3ee4253383fa7486c4b` |
| `switch/PACKED_SUBSCRIPTION_COUNT_X11.log` | `cd44c879fdba7978f499f9b99c1627f8590f0283ee4a70f073a470c566086387` |
| `switch/PACKED_SUBSCRIPTION_DIRECTORY.log` | `367c6ea521f83ff3bb9236606d0aaa12330a0207f1143f6f0a1ecc41095cab15` |
| `switch/PACKED_SUBSCRIPTION_DIRECTORY_X11.log` | `6a00eb0534a52616872680147549dc310a82ea92e31dade612dd4154f5eee282` |
| `switch/PACKED_SUBSCRIPTION_IDENTITY.log` | `f7b68222b8c2eaca844bc98bcce4a5bd724fc0a888041de58aa00e86e34f62e9` |
| `switch/PACKED_SUBSCRIPTION_IDENTITY_X11.log` | `fabf2478cf21ee0eae65bc61d401e70fcfce30f8aed945967c804cc406c332c2` |
| `switch/PACKED_SUBSCRIPTION_INPUT.log` | `6601ee45d2071d336f1b5879daf969c3471404dfb4a3c85d4e2752b1549d46e0` |
| `switch/PACKED_SUBSCRIPTION_INPUT_X11.log` | `408d4c0ac9a0965ad604a38da0fc89c73b5585c19762fafc5b59fd5e67efde4e` |
| `switch/PACKED_SUBSCRIPTION_MAP.log` | `2a9e3d3b472d4ae6a9770a1e45ef63b432008271ae7e23bb26578a1323681e5a` |
| `switch/PACKED_SUBSCRIPTION_MAP_X11.log` | `e39d402e2f7c1c3903f04586b0a8b4406f05ab4bf15acd9285e1e17d4bddb8f4` |
| `switch/PACKED_SUBSCRIPTION_NAME.log` | `233232f0330323cb8051fcc10f8779d2243d7399069bfa8629511b25c86d09be` |
| `switch/PACKED_SUBSCRIPTION_NAME_X11.log` | `7fdf65e8cadef31e00454dc3cf48e9276ec3ab58cef6a07e01fe6804e32a9537` |
| `switch/PACKED_SUBSCRIPTION_PICKER.log` | `126f5c5ff1955cb7c8522bf5da8b96770dbd4c3e160bdbf3493ba9526ee75706` |
| `switch/PACKED_SUBSCRIPTION_PICKER_X11.log` | `9a724f543d5f5f2e9467dd14002b171e751a08166a6027265edc713479e9ab90` |
| `switch/PACKED_SUBSCRIPTION_SWITCH.log` | `39b497c250b208c944fa744d3d5970f778e32417a0d068a29b16ee73562a9f1b` |
| `switch/PACKED_SUBSCRIPTION_SWITCH_X11.log` | `e96320ed7bee50d0b536480648442ad0021e13ddb31a346317500c96db37cfc8` |
| `refresh/PACKED_DEGRADED.xml` | `b3283a7c28483d46d95b80ff7d073ba435515d61cc2a425eea0beddbc45ce97a` |
| `refresh/PACKED_MOUSE_HANDOFF.xml` | `1b62423fbc8c45b8a03e3db99fdfd3b71b9fbac9e746583c7aa4a7f7e8c141ee` |
| `refresh/PACKED_SUBSCRIPTION_COUNT.xml` | `e6485170540b65db0e861bccfe5150420984619124768cf96319bdc1470b7cc9` |
| `refresh/PACKED_SUBSCRIPTION_COUNT_X11.xml` | `db9c21aa41431f059265ddcac12e68d3cb844af5c15733f53cc20c1bb2e4f4bd` |
| `refresh/PACKED_SUBSCRIPTION_DIRECTORY.xml` | `ec277e0729a0e1590f7efca028751d054ac20d515936396774ba5c01a3cd21b7` |
| `refresh/PACKED_SUBSCRIPTION_DIRECTORY_X11.xml` | `0b84a6d0ce9a348edd55aa2e4086f9ac9c8dff38545a4a54eec727846ac0a462` |
| `refresh/PACKED_SUBSCRIPTION_IDENTITY.xml` | `8d431a0ef39e347a372c32429c01f85154b6f76eda6075e592711e742fb42410` |
| `refresh/PACKED_SUBSCRIPTION_IDENTITY_X11.xml` | `acd278b4e485274d08dfac04e6ed978b0b3d063044f91227cf67fcd6abf1cdcd` |
| `refresh/PACKED_SUBSCRIPTION_INPUT.xml` | `27bb52219b914414d736a9b7261275b2bba88616c7254f483c9e859c807bf7af` |
| `refresh/PACKED_SUBSCRIPTION_INPUT_X11.xml` | `c4e4fa0c5c8895e6b67fc983e7f3c5d36be640409a87003c2dd1e8ef08aa5e9e` |
| `refresh/PACKED_SUBSCRIPTION_MAP.xml` | `6f604b11ee77185c4fcea376be12d513f94cd1f57aeaf1969c841ee539d808f1` |
| `refresh/PACKED_SUBSCRIPTION_MAP_X11.xml` | `86dde10a82ffe84bb812663b8d7249e3ee82525d699adefc1c4539c6c17616f4` |
| `refresh/PACKED_SUBSCRIPTION_NAME.xml` | `799425ca40f4fd938d76f6ea1f107f3a1e736700cb7b1f38eac8de8f3986fb68` |
| `refresh/PACKED_SUBSCRIPTION_NAME_X11.xml` | `1becebc81f4fb5f1ed3058997fad76f79559cec6480c602ea53476431d76a150` |
| `refresh/PACKED_SUBSCRIPTION_PICKER.xml` | `6a5eaaa1f290d5f581d389ed051e6d06831b5dcbceb0206ca1c26f2d14d3b3b6` |
| `refresh/PACKED_SUBSCRIPTION_PICKER_X11.xml` | `95e63374eb6a39142c616b9315d1e42a3b6328b519fc5defd05e2c537b04887a` |
| `refresh/PACKED_SUBSCRIPTION_POPUP.xml` | `eb90c7b80e49f18e164f8b35f5d775a76b4159c4123d00c63e5641bc0900e563` |
| `refresh/PACKED_SUBSCRIPTION_POPUP_X11.xml` | `bac50a7751284e935995370af8d3802959b2b7adcf28f685d784124120085905` |
| `refresh/PACKED_SUBSCRIPTION_PRESS.xml` | `395e0b108adb7594946a872dfdc9a496f2dff10eac46e017f84afef956a48224` |
| `refresh/PACKED_SUBSCRIPTION_PRESS_X11.xml` | `3a86f3e1f09e4107c63b435996228f0de8b48844d80f9a56d03e0337735c86d0` |
| `refresh/PACKED_SUBSCRIPTION_SWITCH.xml` | `775e3b01052dac6bc0bc420b6ab13d8f70c8739c5d8103ae0edd070a2857445a` |
| `refresh/PACKED_SUBSCRIPTION_SWITCH_X11.xml` | `2936219025f71abbbfc019bbf9de2c34252eb046793202d99857fa444a3656b4` |
| `refresh/PACKED_DEGRADED.log` | `0d4abaab507252d2f2bbe29d10c68f48147059a3b84f72a11d55c96d378be6c7` |
| `refresh/PACKED_MOUSE_HANDOFF.log` | `8cdeca27d0a1893103fa00de18040ba0adc40cbcd4d6907da3596dbe47a0fab3` |
| `refresh/PACKED_SUBSCRIPTION_COUNT.log` | `e82126ff918d4a51146131c5e6899d2e3915cf1bbd8711022f0d87f42e463642` |
| `refresh/PACKED_SUBSCRIPTION_COUNT_X11.log` | `f7a0a970c84bda6f4a4e3a6dd26248dba1ca718e61e3cddf3ec59afdb5d43afc` |
| `refresh/PACKED_SUBSCRIPTION_DIRECTORY.log` | `93347d3b87a4219ffa3ccc6444515f322e981800abbff632894307370d5ac7e5` |
| `refresh/PACKED_SUBSCRIPTION_DIRECTORY_X11.log` | `4e42ee398c1a9b046e0bf27522c07dd7ce06659d21fe112c235d08db316951a1` |
| `refresh/PACKED_SUBSCRIPTION_IDENTITY.log` | `bbacbbb07679b0c7d1380de5310aa4d50d11814ca05a9a827c4708001bdf9357` |
| `refresh/PACKED_SUBSCRIPTION_IDENTITY_X11.log` | `be5a21a5a9b5f73216892c4e6d994dec23e9d9387b196157462fc44499f2738a` |
| `refresh/PACKED_SUBSCRIPTION_INPUT.log` | `ca00ca4f9d78d6ff99b17127c3c688532622cdbe44fe56dcf0e23e1cc5cacf7a` |
| `refresh/PACKED_SUBSCRIPTION_INPUT_X11.log` | `a38bb93addbefc977645a55f80ae7bfd792b3d165c2d7051106302b98d12b50d` |
| `refresh/PACKED_SUBSCRIPTION_MAP.log` | `cde46b0abf1d376624843e9c857bdb00ff5e5034c3a5089594edb5a339693a20` |
| `refresh/PACKED_SUBSCRIPTION_MAP_X11.log` | `1271f6928d81f8c4ddd20575fce379ac3caee5270c363cbb39ff8342963f5ee2` |
| `refresh/PACKED_SUBSCRIPTION_NAME.log` | `b5798db230513895bfbaccda2a570709a5da45573f0cf5878661534378c557c7` |
| `refresh/PACKED_SUBSCRIPTION_NAME_X11.log` | `9d7b3a5165dc67866d514b99261ed5e07ccba512f15e2927327ea7e06beb5c8a` |
| `refresh/PACKED_SUBSCRIPTION_PICKER.log` | `2f3297b3a117fc78fac9a6f2fd1a19db75f8aa381db9916672773548fbdee36a` |
| `refresh/PACKED_SUBSCRIPTION_PICKER_X11.log` | `e23d0ea01fb8feb220ef5cb9d13eff088a5297d3fc4b61537859f40f7104ed3d` |
| `refresh/PACKED_SUBSCRIPTION_POPUP.log` | `5cdd6473e95306e8fee7d4f5aa8284621009e116a24369f894b6c9933ef247bd` |
| `refresh/PACKED_SUBSCRIPTION_POPUP_X11.log` | `7ca3bd5b8504c77e2ddaf0d9f96e82f336c42316c1d067989d7818eb9513f295` |
| `refresh/PACKED_SUBSCRIPTION_PRESS.log` | `a7afe3c14d5be8923d00cd1396f5d15a93fe6947dac6f1a11dbf58a78d28a5cc` |
| `refresh/PACKED_SUBSCRIPTION_PRESS_X11.log` | `68a4bbfc57e634df5c59f4907df3786edff309d7e1184570e9f835750e583854` |
| `refresh/PACKED_SUBSCRIPTION_SWITCH.log` | `67602be33a79586df3c7535a1ee540c49aabc4a9aa506603c3395502a9e0bce1` |
| `refresh/PACKED_SUBSCRIPTION_SWITCH_X11.log` | `9dbd1da9dcf729ff8c7fcda7ac74868b70f92929285c3ec112f48591a77f4da2` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `ec474c9193a08c6d67f585c6e49b82445641046a54147937990981f1c0ab1015` / `7ea72b61e7e981764804a287ae1cd50eda1a47aa47387e7b0e0348c6a9051af9` |
| `A.log` / `B.log` / `vm-serial.log` | `01517834bea867d5bef76a41a419bf20cf196f95b6d06ea40e346902027db4a1` / `9d97231ca09d326f94126154b6a71322f0080c8459f7f1701b96547e3ff92e27` / `f0502c19ff900c7248da44bc9ba5e1c118a7cdce41b8c8c7fa79114fd672b0a4` |
| `vm-serial-run1.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `cf52f41da1da459bc5579854c95f98e35ec62840f111936b2a2bdfe107056080` / `4cffe9bbc75f540384910fb52b3691b0efb532e95705897dfee1cddd8d5a45a5` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `release_archive_gui.py` кандидат / родитель | `6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb` / `301d42844b2a8b7cf987221483f9f7edef408607dab634dbce088d62baddf389` |
| `test_release_archive_gui.py` кандидат / родитель | `c53ebdf8eab71eafc779b7e2d31fa49201001672465a08bb724fe432d694f4cb` / `6229b2f042c129ac48cca14ffab5731d6aa4567f9d223d770f6308758ba8979c` |
| `gui_dashboard_prefix.py` / `test_vpn_ui_dashboard.py` | `baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1` / `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний отчёт MD / JSON | `bdf8085d07850a788d0354cc8aaaa050e57d3fff834e61fc2c0020beec21f79a` / `073595b90e0c679e4f53eecf7ec28f7133f66767d1535dbdb7b0c4e56f129b3e` |
