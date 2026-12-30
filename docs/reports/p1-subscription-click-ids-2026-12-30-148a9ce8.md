# ThinkCentre · P1 · Щелчок по второй подписке с разными именами источников (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM Qt оба имени источника обработаны корректно:
родительский набор (`sub:primary`) и панельный (`sub:main`). **PANEL_STATE 8/8, X11 14/14,
DASHBOARD 112/112, PANEL 4/4, PRIOR_XML 112/112; CONTRACT=PASS UNIQUE=124 PANEL_STATE=8
X11=14.** На родителе в обоих режимах ожидаемо падают ровно **4 мышиных** сценария (до
щелчка, `sub:main` != `sub:primary`), а 4 клавиатурных проходят (`BASELINE 4 failed,
4 passed`; `BASELINE_X11 4 failed, 10 passed`); в кандидате все 8/8 и 14/14 проходят.
REPACK/PREFIX: R4 `d26f2038…` (2 232 428 Б, sidecar `cc11330e…`, манифест 636); два
временных префикса (`reference`, `r4`) с `PREFIX=PASS`; модули до и после совпали побайтно;
`IMPORTS=PREFIX` во всех фазах; управляющих запросов 0. Поставляемое дерево R4 и рабочий
шлюз не менялись. Гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`), образ не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-click-ids-2026-12-30-148a9ce8` |
| task_sha / task_sha256 | `19f28637587f93c05ced386dc3a7a3989c9ee9d6` / `a5c392f042b6649b2ff827a2fcc3bde77ee0a897af410d818f9b5442f5492fe1` |
| candidate / parent | `148a9ce89c691594c3ed4e75352d3b4af235d04a` / `d8f685889c97872b7f3563e0e6a33a440b173518` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-click-ids-20261230` / `82e17c7b4702df40d3850e6a83972f54d48b34a214e7d311e6431533dbaddaf3` |
| candidate_tar / parent_tar | `19e1cb28d2ac8ea4155bbaf74520116624ba59cde3a9feffec6acc9ff5e6e131` / `c4a1173d15684b35238964e446af9300ae930d9c0a8406f3415e53126ecae273` |
| files / control.tar | `3bf5cd2097117359e772070a41ba73f50904616e7f872944f08a330c1dbe1802` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` |
| dashboard.py / old-dashboard.py | `5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6` / `d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4` |
| prefix.py (driver) / pipeline.py | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` / `fee07b5520fbac37dc90604b3bd9dca3cdf0805beb940ede590f64aaaec00f9a` |
| old-pipeline.py / gui | `8a2bbe77992a41b0c12b1551eafcf7cfed0fbd7c88ad4a9ce9e9d2de22bcab62` / `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` |
| delta / names | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `268e1fc0069840016bf36148d72808892d83c4f1` / `a96f54ef9d71182288398ee8e6759defe1b33ec90e117dc9e6b608f83f7108e0` / `a3390df9ab4ef9d068dacf0ac836ca8a468ee2e0b4b0cc453239066b9bf3c1d9` |
| baseline v0.2.0 / R4 / sidecar | `ae5c6b30…` (2 210 773 Б) / `d26f2038…` (2 232 428 Б) / `cc11330e…` |
| Время | `started_at_utc=2026-12-30T12:12:30Z`, VM `12:16:00–12:29:57Z`, гость `12:17:35–12:29:20Z`, `finished_at_utc=2026-12-30T12:31:20Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `148a9ce8…`; изменены
  ровно два файла тестов — `tests/test_vpn_ui_dashboard.py` и
  `tests/test_subscription_pipeline.py`; поставляемое дерево R4 не менялось (`delta` — 7
  файлов R2→R4, `names` — 39, сверка с `bd7db509…` и `71c85e43…` — без отличий); бандл,
  архивы, прежние отчёты (`268e1fc0…`, `b65a56b1…`, `113606bf…`) сверены. **Примечание к
  карточке:** в блоке A `cd "$pin"` стоял до двух `git show` и одного `git diff`; PIN
  выполнен с переносом `cd "$pin"` после git-проверок (все пины и сверки — без изменений).
- **INPUTS=PASS:** 13 входов — `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `19e1cb28…`,
  `parent.tar` `c4a1173d…`, `control.tar` `fc95fc4d…`, `dashboard.py` `5a3223e2…`,
  `old-dashboard.py` `d26e7164…`, `prefix.py` `abe6c420…`, `pipeline.py` `fee07b55…`,
  `old-pipeline.py` `8a2bbe77…`, `gui` `42f64410…`, `delta` `eee1e64b…`, `names`
  `5c363e68…`, `prior.xml` `f0bd50e8…`; `sources.sha256` `ecf4d437…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none` (только `lo`), вход только для чтения, отдельный носитель
  результатов, без общих каталогов; `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; Python 3.12.3,
  pytest 8.4.2, PyQt6 6.6.1; расхождений с принятыми проверками нет.
- **REPACK=PASS:** из v0.2.0 собран R4 `d26f2038…` (2 232 428 Б), sidecar `cc11330e…`;
  `MANIFEST=MATCH FILES=636`.
- **PREFIX=PASS (два временных префикса):** `reference` (из parent) и `r4` (из candidate)
  собраны из архива R4; оба `PREFIX=PASS`, `MANIFEST=MATCH FILES=636`; модули
  `reference` и `r4` до и после совпали побайтно — SHA-256 `56561630…`:
  `watch/panel.py` `957bbe00…`, `gui/listing.py` `df40dc03…`, `gui/pages.py` `d7cd319b…`,
  `watch/status.py` `85b7aa26…` (R4), `_desktop/vpn_ui/xgw/backend.py` `203c7943…`,
  `catalog.py` `c87938a3…`, `overview.py` `81e54496…`, `sidebar.py` `9714079c…`.
- **IMPORTS=PASS:** во всех фазах `IMPORTS=PREFIX`; исходники и тесты — из префикса и
  архива, без импортов из checkout.

## Фазы и контрольная серия

| Фаза | Результат | Итог |
| --- | --- | --- |
| BASELINE (parent, old tests) | **4 failed, 4 passed** (42,12 с): 4 mouse падают до щелчка на `sub:main` != `sub:primary`; 4 keyboard проходят | PASS (ожидаемо) |
| BASELINE_X11 (parent, old tests, xcb) | **4 failed, 10 passed** (80,80 с): те же 4 mouse; 4 keyboard + 6 picker проходят | PASS (ожидаемо) |
| PANEL_STATE | **8 passed** (48,94 с) | PASS |
| X11 | **14 passed** (77,23 с) | PASS |
| DASHBOARD | **112 passed** (230,37 с) | PASS |
| PANEL | **4 passed** (10,93 с) | PASS |
| PRIOR_XML | `f0bd50e8…` доступен; 112 ключей совпали с `DASHBOARD`, все `passed` | PASS |
| CONTRACT | **CONTRACT=PASS UNIQUE=124 PANEL_STATE=8 X11=14** | PASS |

- `steps.log`: `BASELINE RC=1`, `BASELINE_X11 RC=1`, `PANEL_STATE RC=0`, `X11 RC=0`,
  `DASHBOARD RC=0`, `PANEL RC=0`; `C_RC=0`.
- **Контрольная серия:** в `BASELINE` и `BASELINE_X11` по 4 падения, все — мышиные
  (`live-mouse`, `stale-mouse`, `waiting-mouse`, `mobile-mouse`), текст ошибок содержит
  `sub:main`, `sub:primary`, `index.data`, `UserRole`; 4 клавиатурных в каждом режиме
  проходят. `contract-check`: `BASELINE EXPECTED_MISMATCH=4 FIXED=4 PRESERVED=4`;
  `BASELINE_X11 EXPECTED_MISMATCH=4 FIXED=4 PRESERVED=10`.
- **Кандидат:** `PANEL_STATE` 8/8 и `X11` 14/14 — оба имени обработаны (панель `sub:main`,
  демо-набор `sub:primary`); проверены обе строки попапа, центр второй строки, настоящий
  щелчок, одна активация индекса 1, закрытие попапа, `1/2` → `2/2` при нуле ответов,
  сохранение выбора после свежего замера и перехода в «Подписки», отдельная мобильная
  группа, 0 POST.
- **Множества:** `PANEL_STATE` 8 = новые `test_panel_state_reaches_second_subscription`
  (`live/stale/waiting/mobile × keyboard/mouse`); `X11` 14 = 8 новых + 6 прежних
  `test_subscription_input_reaches_second_catalog`; `PANEL_STATE ⊆ X11` по ключам;
  `X11 − PANEL_STATE = 6` (все в `DASHBOARD`); объединение `DASHBOARD 112 ∪ PANEL 4 ∪
  PANEL_STATE 8 ∪ X11 14` = **124** уникальных; `PRIOR_XML` 112 = `DASHBOARD − 8 новых`.
- **POST:** 0; управляющих запросов нет; HTTP-сервер не запускался; использованы только
  синтетические данные фикстуры, фиктивное ядро и каталог в tmp.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов (180 МБ), новый instance-id;
  `C_RC=0`, `GUEST_INNER_RC=0`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=839`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; образ
  `56c6af44…` не изменён. XML и журналы сохранены приватно; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS`, `PREFIX=PASS` (оба префикса), `IMPORTS=PREFIX`, `BASELINE=PASS`
(4 ожидаемых мышиных отказа), `BASELINE_X11=PASS` (4/SAME), `PANEL_STATE=PASS` 8/8,
`X11=PASS` 14/14, `DASHBOARD=PASS` 112/112, `PANEL=PASS` 4/4, `PRIOR_XML=PASS` 112/112,
`CONTRACT=PASS` (`UNIQUE=124`), `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
Выбор второй подписки щелчком и клавишей ↓ подтверждён для обоих наборов имён источников;
родительский дефект воспроизведён как 4 мышиных отказа до щелчка в каждом режиме и
исправлен в кандидате; поставляемое дерево R4 и рабочий шлюз не менялись. `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`. Приёмка архива на рабочем шлюзе требует отдельного решения
владельца, новой проверки, проверенной копии и возврата к R2.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `ecf4d4376e6860b2ebd1be2e3126f2086feb53ebfc71a1d78289553ef96c83d0` |
| R4-архив / sidecar / `archives.sha256` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `71e54020add9589710bc44f6545aee3cf547134670de24ee75190c1b1610e60e` |
| `BASELINE.xml` / `BASELINE_X11.xml` | `53bbc2c0aaf80127af962e25f4c5b8d1cb023f509e78753ecfa8dba4fcd7b9a6` / `bc19086f5780fcf4a381412917302650e5e08e4bc06302203882515d470836a2` |
| `PANEL_STATE.xml` / `X11.xml` / `DASHBOARD.xml` / `PANEL.xml` | `118ee1edf6c9a71d393e257be7db73b93157c35f4e02b75b9b96e4526b1b9686` / `f7b9611ca0130c32d099c0229f783f957c92dbe4e71c9c8b119127ffd74ecf02` / `5f64b10922b52ee400d81ab92b30c3134c4be5e9806a9c1263ee9a48f8ed50a7` / `bda99e5178fc770b4af3240f0fa1d0061fb94a060b7fe9528a8866d4e7b6d601` |
| `BASELINE.log` / `BASELINE_X11.log` | `d045710b0cdd948b581b9d44c7c81fe21e9347d8bf2bbe68925b0cb01be5d3f8` / `12217e6820023041100cafcf76f5918e7ac18d4f76ea8d0905de77f3e724467e` |
| `PANEL_STATE.log` / `X11.log` / `DASHBOARD.log` / `PANEL.log` | `b4a7b5e989f650b24e2ce94dd0bf40c253f6314ce6043c41a92b8cc69cf11959` / `c46d123f11ad7d0ad8f44cc7f189228b2f633ca866b07253556ed9bb121cd09f` / `bd86572b2b5cee5cb85f20078ef2765613a4b18323bd84a1b812dffb6a1da8e8` / `b257f5e083045b4b9d146fe88b8f421aa1c2bdc1aabddca957ad6f34cdc23cef` |
| `reference-modules-before/after` и `r4-modules-before/after` | все четыре: `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `reference-stage.log` / `r4-stage.log` / `REPACK.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `a2807d8cfddae9e83a732c12155a85ec4819645a07230d364faf59a492831c0e` |
| `steps.log` / `contract-check.log` / `C.log` | `b06b538398c6e05a2763ebb34b9c995f29d31ae2483958831632fd6127ba4d6a` / `99c36d47e0ba35c382327e2f0fbf1e0d7eae232b2e6a1d59bda6160dc811062b` / `2c339a157516512966db2067941418fba6de879648894385ec8c1e5b5d997ac3` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `ce5e1dada988cc5254a6fd7fc2534600e322762bf20ec68622a7c7dba234906b` / `d8013175c408b599b76fc1f764e0fab24b1145c8d71aebeccffc73b3fdfcdbbb` / `72962319e9afaf77ff6cd35e470a219b9512c9e3d28b910f6b95ca58f0e1c737` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
