# ThinkCentre · P1 · Выбор второй подписки по щелчку в X11 (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM Qt подтверждены все 16 фаз: **BASELINE — 6 отказов
ровно по отсутствию нумерации `1/2`**, **PARENT 6/6, INPUT 6/6, REVERSE 6/6, REPEAT 6/6,
X11_REVERSE 6/6, X11_REPEAT 6/6**, **TARGET 8/8, DASHBOARD 112/112, X11 24/24, SIDEBAR 44/44,
WINDOW 9/9, MAP 1/1, LISTING 13/13, BUILTIN 3/3, ACCESS 2/2**; штатный `contract-check`
прошёл полностью: `UNIQUE 184`, `ORDER=PASS FORWARD=6 REVERSE=6 REPEAT=6 X11_REVERSE=6
X11_REPEAT=6`, `BASELINE … NUMBERING=6/6`, `PRIOR_XML=PASS PREVIOUS=106/106`. 0 POST;
поставляемое дерево R4 и рабочий шлюз не менялись. Сценарий проверяет геометрию обеих
строк и данные модели в точке ввода, один щелчок по второй строке, единственную активацию
индекса 1, закрытие списка, фильтр второй подписки и её сохранение — без требования,
чтобы наведение заранее переключало `currentIndex`. Прежняя блокировка X11 снята:
`X11` 24/24, `X11_REVERSE` и `X11_REPEAT` по 6/6. Гость штатно выключен (`QEMU_RC=0`,
`SHUTDOWN=PASS`), образ не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-click-2026-12-30-8a352eee` |
| task_sha / task_sha256 | `33926cfa3256fe26c3d79382d0d0be309d3d3150` / `b70dc1b94e9d3b1d8a90c01f8f4266d5240a14d55c8ec3545c08fa2db7b4820a` |
| candidate / parent | `8a352eee889b4424e62babbe6d7f9b185e602817` / `3f1c8f23009a95062307f16fa3f922c6378cdfa5` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-click-20261230` / `dc6ec1171969caccf89b3bac7e09d497250cfd67a7196235fab361e1211476c0` |
| candidate_tar / parent_tar | `327e62d882660f0d562100db3889b249e46f9bc739edc6230fbc1258dbcbac83` / `a1267e7a1c9fba09a7655ade1e71fde26f891e7747b4a3e42b5a1084f4ba976b` |
| files / control.tar / dashboard.py | `8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` / `d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4` |
| gui / delta / names | `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` / `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `2089e0c71227b25237bfb541cdfc1d04d0cefe81` / `503e646529df6b6b3decf78378ee4037e52c724fdc63632296c629266f187552` / `f20717c18d84f95242c58f5eb2417d9c9be05f8c3f505b1643088fa7ff443dea` |
| prior DASHBOARD.xml | `464254bf2d3f46ee1db65aca7822a3f0b6c011fd9db838c1a12ce7e54ceb5e72` (106/106, доступен) |
| Время | `started_at_utc=2026-12-30T08:02:30Z`, VM `08:03:54–08:19:33Z`, гость `08:06:32–08:19:21Z`, `finished_at_utc=2026-12-30T08:21:39Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `8a352eee…`; изменён
  только `tests/test_vpn_ui_dashboard.py`; поставляемое дерево R4 не менялось (`delta` — 7
  файлов R2→R4, `names` — 39, сверка с принятыми `bd7db509…` и `71c85e43…` — без
  отличий); бандл, архивы, прежние отчёты (`2089e0c7…`, `d13efbf4…`, `df7906be…`,
  `a82f3573…`) сверены. Пин `gui` `42f64410…` и `dashboard.py` `d26e7164…` совпали.
- **INPUTS=PASS:** 8 входов — `candidate.tar` `327e62d8…`, `parent.tar` `a1267e7a…`,
  `control.tar` `fc95fc4d…`, `dashboard.py` `d26e7164…`, `gui` `42f64410…`, `delta`
  `eee1e64b…`, `names` `5c363e68…`, `prior.xml` `464254bf…`; `sources.sha256` `3634ace7…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none` (только `lo`), вход только для чтения, отдельный носитель
  результатов, без общих каталогов; `qemu-img check` без ошибок; исходный образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` (как в принятых
  проверках; расхождений нет); Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1.

## Фазы (одна полная сессия, 16 фаз)

| Фаза | Результат | Итог |
| --- | --- | --- |
| BASELINE (control R2 + новый тест) | **6 failed** (30,13 с); все 6 — `initial.startswith("1/2 · primary")` ложно на `primary  ·  отвечают 15`, строка 402; других причин нет | PASS (ожидаемо) |
| PARENT | **6 passed** (24,64 с) | PASS |
| INPUT | **6 passed** (31,60 с) | PASS |
| REVERSE | **6 passed** (21,85 с) | PASS |
| REPEAT | **6 passed** (26,75 с) | PASS |
| X11_REVERSE | **6 passed** (34,74 с) | PASS |
| X11_REPEAT | **6 passed** (28,84 с) | PASS |
| TARGET | 8 passed (18,24 с) | PASS |
| LISTING | 13 passed (5,75 с) | PASS |
| BUILTIN | 3 passed (8,84 с) | PASS |
| ACCESS | 2 passed (7,45 с) | PASS |
| DASHBOARD | **112 passed** (281,93 с) | PASS |
| SIDEBAR | 44 passed (19,96 с) | PASS |
| WINDOW | 9 passed (33,47 с) | PASS |
| MAP | 1 passed (9,24 с) | PASS |
| X11 | **24 passed** (67,20 с) | PASS |

- `steps.log`: `BASELINE RC=1`, все остальные 15 фаз `RC=0`; `C_RC=0`.
- **BASELINE:** 6 отказов только по нумерации `1/2` (строка 402); отсутствие нумерации в
  control R2 не устанавливает причину симптома на рабочем экране.
- **contract-check (штатный, без обхода):** `TARGET 8 PASS`, `DASHBOARD 112 PASS`,
  `SIDEBAR 44 PASS`, `WINDOW 9 PASS`, `MAP 1 PASS`, `LISTING 13 PASS`, `BUILTIN 3 PASS`,
  `ACCESS 2 PASS`, `X11 24 PASS`, `INPUT 6 PASS`, `PARENT 6 PASS`, `REVERSE 6 PASS`,
  `REPEAT 6 PASS`, `X11_REVERSE 6 PASS`, `X11_REPEAT 6 PASS`; `BASELINE … NUMBERING=6/6`;
  `ORDER=PASS FORWARD=6 REVERSE=6 REPEAT=6 X11_REVERSE=6 X11_REPEAT=6`; **`UNIQUE 184`**;
  **`PRIOR_XML=PASS PREVIOUS=106/106`**.
- **POST:** 0; фикстуры `dashboard` не зафиксировали управляющих запросов; реальный опрос
  не инициировался.

## Что проверяет новый сценарий

- Исправлен помощник `_click_second_subscription`: после открытия попапа и наведения на
  обе строки проверяются координаты (`visualRect`), попадание точки в `viewport` и
  **данные модели в точке ввода** (`view.indexAt(point).data(UserRole) == "sub:backup"`);
  затем один щелчок по центру второй строки; требуется `picker.currentData() ==
  "sub:backup"` и закрытие попапа. Условие «наведение уже переключило `currentIndex`»
  удалено (на X11 оно не обязательно, что и вызвало прежнюю блокировку).
- В сценарии проверяются: один сигнал активации индекса 1, отсутствие строк первой
  подписки, содержимое второй подписки после свежего ответа, выбранная подписка в разделе
  «Подписки», 0 POST; для клавиатуры — ↓; для трёх вариантов ответа (свежий, устаревший,
  без замера); все шесть идут вместе в `INPUT`, `REVERSE`, `REPEAT`, `X11_REVERSE`,
  `X11_REPEAT`, входят в `DASHBOARD` 112 и `X11` 24.

## Идентификаторы, порядок, пересечения и прошлый XML

- **184 уникальных идентификатора** = `DASHBOARD 112 + SIDEBAR 44 + WINDOW 9 + MAP 1 +
  LISTING 13 + BUILTIN 3 + ACCESS 2`; наборы попарно не пересекаются; `TARGET 8` и
  `X11 24` — подмножества объединения; пропусков нет.
- **Порядок:** `INPUT` = `live-keyboard, live-mouse, stale-keyboard, stale-mouse,
  unmeasured-keyboard, unmeasured-mouse`; `PARENT`, `REPEAT`, `BASELINE`, `X11_REPEAT` —
  тот же порядок; `REVERSE` и `X11_REVERSE` — точная обратная последовательность; шесть
  новых в `DASHBOARD` и `X11` идут в прямом порядке (подтверждено contract-check).
- **Точные пересечения:** `TARGET ∩ DASHBOARD = 2` (каталог подписок, picker),
  `TARGET ∩ LISTING = 5`, `TARGET ∩ BUILTIN = 1`, `TARGET ∩ X11 = 8`;
  `X11 ∩ DASHBOARD = 16`, `X11 ∩ WINDOW = 2`, `X11 ∩ LISTING = 5`, `X11 ∩ BUILTIN = 1`,
  `X11 − TARGET = 16`; `PARENT = INPUT = REVERSE = REPEAT = BASELINE = X11_REVERSE =
  X11_REPEAT` по ключам = 6 новых сценариев; `PRIOR_XML ∩ DASHBOARD = 106`,
  `PRIOR_XML ∩ new = 0`, `PRIOR_XML = DASHBOARD 112 − 6 новых`.
- **PRIOR_XML=AVAILABLE/PASS 106/106:** `DASHBOARD.xml` предыдущей проверки (`464254bf…`)
  доступен; все 106 прежних идентификаторов совпали и имеют `passed`. Локально сохранены
  `DASHBOARD.xml` и `WINDOW.xml` для следующей сверки; в отчёт не публикуются.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, принятый образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ,
  `-nic none` (только `lo`), вход только для чтения, отдельный носитель результатов,
  новый instance-id, без общих каталогов; Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1;
  `C_RC=0`, `GUEST_INNER_RC=0`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=939`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; принятый
  образ `56c6af44…` не изменён.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`BASELINE=PASS` (6/6 по нумерации), `PARENT=PASS` 6/6, `INPUT=PASS` 6/6,
`REVERSE=PASS` 6/6, `REPEAT=PASS` 6/6, `X11_REVERSE=PASS` 6/6, `X11_REPEAT=PASS` 6/6,
`TARGET=PASS` 8/8, `LISTING=PASS` 13/13, `BUILTIN=PASS` 3/3, `ACCESS=PASS` 2/2,
`DASHBOARD=PASS` 112/112, `SIDEBAR=PASS` 44/44, `WINDOW=PASS` 9/9, `MAP=PASS` 1/1,
`X11=PASS` 24/24, `PRIOR_XML=PASS` 106/106, `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
Прежняя блокировка X11 снята: выбор второй подписки щелчком и клавишей ↓ подтверждён в
offscreen и X11, включая обратный порядок и повтор; контроль R2 даёт ровно шесть отказов
по нумерации; `contract-check` и `ORDER` пройдены, 184 уникальных идентификатора, 0 POST.
Поставляемое дерево R4 и рабочий шлюз не изменялись. `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`. Установка R4 по-прежнему требует отдельного решения владельца,
новой проверки, проверенной копии и возврата к R2.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `3634ace7cb54a551241a30e196f4ad77018b9ee1f3950f9071c5d8490de33401` |
| `BASELINE.xml` / `PARENT.xml` / `INPUT.xml` | `b1f36a35d523751be066122c71c349a411f05d6cb0e1d569d1503ea73a2ba5b5` / `b11cc97187aa320863359439091ba886f59c3dbda1b8d97dba2f7b5208d84ea8` / `49d38db82ea801619eb91e8381b0cbad1864297caff5c53b6dac9a03a157f667` |
| `REVERSE.xml` / `REPEAT.xml` | `60635b1767844d681f30c41965fc202987da3357a9351842efcd1d2387fcc15f` / `b95c173234d36a69eea826417afc475c1651a98a413aceb3885395030539c1f1` |
| `X11_REVERSE.xml` / `X11_REPEAT.xml` / `X11.xml` | `d9c3af87cd047e4af7676439f34fac3e11f6c119b17ab122db6b959c9c5331f5` / `8f8650f7aee282fa620fbed110aec8c070c527292f2e9dbf5f89c81e93cc7103` / `5b710887b5ec579afacc3acb5e8f13a736c47308a588a8be1aa263e4bdc5d9c5` |
| `DASHBOARD.xml` / `WINDOW.xml` | `424fa1dff3e87f9fdfa8fb09c8b76e0ce7a45c98a288e484a726d3a7bda19707` / `f53c46f5345dbe11356f45d6991834692b2b66dfcd684bbf148c3b804ef8254a` |
| `steps.log` / `contract-check.log` / `C.log` | `7154fe17129aeb5fb08a4383834bafefa135151bb75e1e1e2a2c360dcdef3ffc` / `9b59345c28be86fc19ce48020663dfd8ede721192c7a421b31d37c4bc375b29d` / `689704d130c22df991b99e3c3e3054d77f485b3c0ff56909b9308941408aa436` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` | `b34bb53d216b070b9e6f2aa002d83c4c5f38a83a224c37bb28a9b4ac2951131a` / `ba9205afc77eadb2be5080f0c06a138a924dc4cfc5ec3f30ad1999b8b1a06f41` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `be7b88bfabed1cb27b12730cc527cf61cc2e6580f0abc9fde987bb2a83eee19d` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
