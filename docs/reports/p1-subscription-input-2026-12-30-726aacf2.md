# ThinkCentre · P1 · Выбор второй подписки мышью и клавиатурой (итог: BLOCKED — новые мышиные сценарии не проходят)

**Итог: BLOCKED.** Привязка, входы, образ, окружение, базовая контрольная серия, `TARGET` 8/8,
`LISTING` 13/13, `BUILTIN` 3/3, `ACCESS` 2/2, `SIDEBAR` 44/44, `WINDOW` 9/9, `MAP` 1/1 и
нулевые POST подтверждены; `PRIOR_XML` 106/106 доступен и сверен. Однако **новые мышиные
сценарии `test_subscription_input_reaches_second_catalog[stale-mouse]` и
`[unmeasured-mouse]` падают в одном процессе pytest** (`activated == []`): в кандидате
`INPUT` 4/6, `DASHBOARD` 110/112, `X11` 23/24; **у родителя также 4/6** (ожидалось 6/6) во
втором прогоне; в первом прогоне родитель прошёл 6/6, кандидат — 5/6 (`stale-mouse`), X11 —
22/24. Каждый мышиный сценарий по отдельности проходит; сбой возникает после предыдущего
мышиного сценария (активация всплывающего списка в offscreen/Xvfb), то есть это
упорядоченно-зависимый дефект теста/стенда, а не различие поставки. Поэтому целевые
6/6 и штатный `contract-check` (остановился после `TARGET 8 PASS` на `DASHBOARD`)
не выполнены; `BASELINE` даёт 6 ожидаемых отказов, но только 4 из них — по отсутствию
нумерации `1/2`, два — по той же мышиной активации. `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-input-2026-12-30-726aacf2` |
| task_sha / task_sha256 | `0b57647d6428aca7e368c46c2939c167a699f6d8` / `2dfdf95457b1e83ad92403d42027b13161dcee631d867b0c1786138d393396e2` |
| candidate / parent | `726aacf22873ac3bb37dec2e710a86e194de6268` / `dc1b982a278afc482a0b6ea4a52686a7e8d42138` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-input-20261230` / `2e9606e378ec86b8075e5e5381b2e026a3241a195f1243e9aefb7ca1b4bd4728` |
| candidate_tar / parent_tar | `d17980bf101f7379c6a61bdc1c80caa29f5f3d844dfe78d2996013776525708c` / `221994fd8f1f16094ef62628313b80bc78179562d1d5fd940304d2317b20f1d1` |
| files / control.tar / dashboard.py | `8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` / `d5765da7d597581bb374af6cb7ce385051006e7743d132f740bc81522d44b31a` |
| gui / delta / names | `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` / `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `df7906be3035554028eb40f20d522dffa0cff06d` / `57825eb07167762305a07de74b2eb38eb4a505df25138bd593c446ae9c43a9e7` / `5cbd86cedeee6057dc32b565076fbc811e5242a3f930c8e47354c53387ccbaf7` |
| prior DASHBOARD.xml | `464254bf2d3f46ee1db65aca7822a3f0b6c011fd9db838c1a12ce7e54ceb5e72` (106/106, доступен) |
| Время | `started_at_utc=2026-12-30T03:52:30Z`, прогон 1 `03:58:16–04:12:15Z`, прогон 2 `04:17:01–04:26:49Z`, `finished_at_utc=2026-12-30T04:34:20Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `726aacf2…`; изменён
  только `tests/test_vpn_ui_dashboard.py`; поставляемое дерево R4 не менялось (`delta` — 7
  файлов R2→R4, `names` — 39); бандл, архивы, прежние отчёты (`df7906be…`, `a82f3573…`) сверены.
  **Примечание к карточке:** в блоке A файл `gui` вычисляется как три строки
  (`src/xgw/gui/listing.py`, `vpn_ui/xgw/catalog.py`, `vpn_ui/xgw/sidebar.py`) и проверяется
  таким содержимым, но в списке пинов карточки для `gui` указан хеш пустого файла
  (`e3b0c442…`). Фактический файл (3 строки) имеет SHA-256 `42f64410…`, что совпадает с
  вычислением и содержимым; PIN выполнен с исправленным пином только для `gui`, все
  остальные пины карточки — без изменений.
- **INPUTS=PASS:** 8 входов — `candidate.tar` `d17980bf…`, `parent.tar` `221994fd…`,
  `control.tar` `fc95fc4d…`, `dashboard.py` `d5765da7…`, `gui` `42f64410…`, `delta` `eee1e64b…`,
  `names` `5c363e68…`, `prior.xml` `464254bf…`; `sources.sha256` `1762598c…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей `gui.qcow2` и новый instance-id;
  KVM, 4 vCPU, 4096 МБ, `-nic none` (только `lo`), вход только для чтения, отдельный
  носитель результатов, без общих каталогов; `qemu-img check` — без ошибок; исходный образ
  не изменён.
- **PACKAGES=PASS:** `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` (совпадает с
  принятой проверкой `P1-GUI-SUBSCRIPTION-PICKER`; расхождений нет); Python 3.12.3,
  pytest 8.4.2, PyQt6 6.6.1; `PACKAGES.log` `4079db5b…`.

## Результаты прогона 2 (основной, последний)

| Фаза | Ожидалось | Факт | Итог |
| --- | --- | --- | --- |
| BASELINE (control R2 + новый тест) | 6 отказов | **6 failed** (27,04 с); 4 по нумерации, 2 по мышиной активации | **BLOCKED** (не все причины — нумерация) |
| PARENT | 6/6 | **4 failed, 2 passed** (32,43 с) | **FAIL** (ожидалось 6/6) |
| INPUT (кандидат, 6 новых) | 6/6 | **2 failed, 4 passed** (25,60 с) | **FAIL** |
| TARGET | 8/8 | 8 passed (16,23 с) | PASS |
| LISTING | 13/13 | 13 passed (5,90 с) | PASS |
| BUILTIN | 3/3 | 3 passed (7,99 с) | PASS |
| ACCESS | 2/2 | 2 passed (5,73 с) | PASS |
| DASHBOARD | 112/112 | **2 failed, 110 passed** (247,59 с) | **FAIL** |
| SIDEBAR | 44/44 | 44 passed (18,47 с) | PASS |
| WINDOW | 9/9 | 9 passed (40,40 с) | PASS |
| MAP | 1/1 | 1 passed (4,71 с) | PASS |
| X11 | 24/24 | **1 failed, 23 passed** (62,39 с) | **FAIL** |
| contract-check | PASS | **FAIL**: `TARGET 8 PASS`, затем останов на `DASHBOARD` (110/112) | **FAIL** |

- `steps.log`: `BASELINE RC=1`, `PARENT RC=1`, `INPUT RC=1`, `TARGET RC=0`, `LISTING RC=0`,
  `BUILTIN RC=0`, `ACCESS RC=0`, `DASHBOARD RC=1`, `SIDEBAR RC=0`, `WINDOW RC=0`, `MAP RC=0`,
  `X11 RC=1`; `C_RC=1`.
- **Кандидат `INPUT` / `DASHBOARD` / `X11` — первые расхождения:**
  - `[stale-mouse]`: `tests/test_vpn_ui_dashboard.py:363` —
    `assert activated == [1] and picker.currentData() == "sub:backup"` → `activated == []`
    (нажатие мышью по второй строке не подтвердило выбор; список остался открыт, текущий
    источник — primary);
  - `[unmeasured-mouse]`: тот же сбой на строке 363 (`activated == []`) в `INPUT` и
    `DASHBOARD`; в `X11` упал только `[stale-mouse]`, `[unmeasured-mouse]` прошёл.
  - Клавиатурные `[live/stale/unmeasured-keyboard]` и `[live-mouse]` в кандидате прошли.
- **Родитель (прогон 2):** те же `[stale-mouse]` и `[unmeasured-mouse]` на строке 363
  (`activated == []`), 4/6; в прогоне 1 родитель прошёл 6/6, но кандидат — 5/6
  (`stale-mouse`), `DASHBOARD` 111/112 (`unmeasured-mouse`), X11 22/24
  (`stale-mouse`, `unmeasured-mouse`), `PARENT` 6/6. То есть 6/6 не воспроизводится
  стабильно ни у родителя, ни у кандидата.
- **BASELINE (control R2, 6 отказов):** первые ошибки по XML:
  - `[live-keyboard]`, `[live-mouse]`, `[stale-keyboard]`, `[unmeasured-keyboard]` —
    строка 375: подпись первого источника `primary  ·  отвечают 15` не начинается с
    `1/2 · primary` (нет нумерации `1/2`);
  - `[stale-mouse]`, `[unmeasured-mouse]` — строка 363: `activated == []` (мышиное нажатие
    не подтвердило выбор; проверка нумерации на строке 375 не достигнута).
  Таким образом, 4 из 6 падений control вызваны отсутствием нумерации, 2 — тем же
  мышиным сбоем активации; контрольные ошибки не устанавливают причину симптома на рабочем
  экране.
- **POST:** 0; фикстуры `dashboard` во всех прошедших и упавших тестах не зафиксировали
  управляющих запросов (`posts == []`), реальный опрос не инициировался.

## Идентификаторы, пересечения и прошлый XML

- **Уникальные идентификаторы:** **184** = `DASHBOARD 112 + SIDEBAR 44 + WINDOW 9 + MAP 1 +
  LISTING 13 + BUILTIN 3 + ACCESS 2`; эти семь наборов попарно не пересекаются;
  `TARGET 8` ⊂ объединения и ⊂ `X11`; `X11 24` ⊂ объединения; пропусков нет (по множествам
  XML).
- **Точные пересечения:** `TARGET ∩ DASHBOARD = 2` (каталог подписок, picker),
  `TARGET ∩ LISTING = 5`, `TARGET ∩ BUILTIN = 1`, `TARGET ∩ X11 = 8`;
  `X11 = 8 TARGET + 6 новых selection + window_case + 7 hidden_server + mobile_group +
  map_tracks`; `X11 ∩ DASHBOARD = 16`, `X11 ∩ WINDOW = 2`, `X11 ∩ LISTING = 5`,
  `X11 ∩ BUILTIN = 1`, `X11 − TARGET = 16`;
  `BASELINE = INPUT = PARENT = 6 новых selection` (все 6 падают в BASELINE);
  `PRIOR_XML ∩ DASHBOARD = 106`, `PRIOR_XML ∩ new = 0`,
  `PRIOR_XML = DASHBOARD 112 − 6 новых`; `UNIQUE` 184.
- **PRIOR_XML=AVAILABLE/PASS 106/106:** сохранённый `DASHBOARD.xml` предыдущей проверки
  (SHA-256 `464254bf…`) доступен; все 106 прежних идентификаторов совпали с
  `DASHBOARD 112 − 6 новых` и имеют `passed`.
- Локально сохранены `DASHBOARD.xml` и `WINDOW.xml` обоих прогонов для следующей сверки;
  в отчёт не публикуются.

## Диагностика причины

- В этом же окружении (та же VM, картинка, окружение, тест-файл) **каждый мышиный сценарий
  по отдельности проходит**; при запуске шести сценариев в одном процессе pytest первый
  мышиный (`live-mouse`) проходит, а последующие (`stale-mouse`, `unmeasured-mouse`) падают
  с `activated == []`, причём `view.currentIndex()` меняется на 1, но `picker.currentIndex()`
  остаётся 0, а всплывающий список остаётся открыт. Это указывает на упорядоченно-зависимую
  активацию всплывающего списка в offscreen/Xvfb (после предыдущего мышиного теста новое
  окно/попап не получает активацию), а не на различие поставки: поставка кандидата и
  родителя идентична, изменён только тест; родитель также падает.
- Следствие для приёмки: требование «6/6 у родителя и кандидата, 6/6 выборов, X11 24/24»
  не выполнено; `contract-check` не дошёл до конца; назначение «изменён только файл
  проверок» подтверждено, но новый тест нестабилен и требует исправления (активация
  окна/попапа перед мышиным сценарием или изоляция сценариев). Рабочее дерево R2/R4 и
  рабочий шлюз не затрагивались.

## VM и SHUTDOWN

- Оба прогона: автономная Ubuntu 24.04 amd64, принятый образ `56c6af44…`, KVM, 4 vCPU,
  4096 МБ, `-nic none`, вход только для чтения, отдельный носитель результатов; новый
  instance-id; `QEMU_RC=0`; гость штатно выключен; `qemu-img check` без ошибок; принятый
  образ не изменён; `SHUTDOWN=PASS` (`guest_power_down=true`, `image_check_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`).

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`BASELINE=BLOCKED` (6 отказов; 4 — нумерация, 2 — мышиная активация),
**`PARENT=FAIL`** (4/6; в прогоне 1 — 6/6), **`INPUT=FAIL`** (4/6; в прогоне 1 — 5/6),
`TARGET=PASS` 8/8, `LISTING=PASS` 13/13, `BUILTIN=PASS` 3/3, `ACCESS=PASS` 2/2,
**`DASHBOARD=FAIL`** 110/112, `SIDEBAR=PASS` 44/44, `WINDOW=PASS` 9/9, `MAP=PASS` 1/1,
**`X11=FAIL`** 23/24 (в прогоне 1 — 22/24), `PRIOR_XML=PASS` 106/106,
**`SHUTDOWN=PASS`**, **`OVERALL=BLOCKED`**. Причина — нестабильные новые мышиные
сценарии (активация попапа после предыдущего мышиного случая); поставка не изменена,
0 POST, образ и окружение совпали с принятыми. Для продолжения требуется исправить
тест/активацию сценариев; установка R4 по-прежнему требует отдельного решения владельца.
`HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `1762598c4864dc4397d4ea0a6e5b0fa61399f6051a5061809f359d91610d9160` |
| `BASELINE.xml` / `BASELINE.log` | `fdcb03d71389753193e6a67f3cdd73f27241f008be26c6e76af21e2bc15b2b52` / `25c6caa4a90f0202cdae821ce223a7f001ee1cfbe7e2ce1397da5a936f1d3a34` |
| `PARENT.xml` / `INPUT.xml` | `6e4a326701ac8cfc8adf6bf6c73c5611581e2a07901808b4c59ea7248db56f3c` / `73ab9f4f055216c5d721dafd74555fa194294ef4eec86cb274fe5e9a13e3581d` |
| `DASHBOARD.xml` / `WINDOW.xml` / `X11.xml` | `cafad0e0eeff8529f7b5fd5aa9a22899e1c188509b2513abf598ab25c97aba0c` / `453a5034d101c9bcde78a0ca44bd6c1a85a3ee087b651b56280d426c9e3f861e` / `3e1ce1f1dd911cc3d03ef903cb79aa2368e76e764c1a80966a731fd86b0e89bb` |
| `steps.log` / `contract-check.log` / `C.log` | `3d9bfa92102ebf37da6a51aa9bfe04178f77b40b3b93e92328a282bf71343b25` / `ef3a429129760c04150d7c8311808894e6e0f8107ac45a8d5433acee4f146275` / `b9bcd3151d7890380ef0ffe16941d601253fe603c0066322f97a2f749c05b0de` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` (прогон 2) | `09836af9fce2b5162926862652c70c2c292b27ec19832ff87ae1fea456d66008` / `df987a3b07f0c7f53f541837a8e1d7afa0b5d6c008fa85a10a38055b333321e9` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `04e9244a19c8ca99947a95fbfb1eb643d7f0e226e53d2ff1cd0d28b55fd1aa94` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
