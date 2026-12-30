# ThinkCentre · P1 · Вторая подписка без свежих ответов и обновление каталога (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM Qt подтверждены все фазы и **128 уникальных
проверок**: **BASELINE 8/8, BASELINE_X11 14/14, PANEL_STATE 12/12, X11 18/18,
DASHBOARD 112/112, PANEL 4/4; CONTRACT=PASS UNIQUE=128 PANEL_STATE=12 X11=18
PRESERVED=124 ADDED=4.** `PRIOR_XML` 112/112, `PRIOR_PANEL_STATE` 8/8 и `PRIOR_X11` 14/14
(доступны, совпали по ключам). Четыре новых сценария
`test_second_subscription_survives_filter_and_refresh[stale|waiting × countries|subscriptions]`
проходят в offscreen и X11: после поиска `NL` у первой подписки стрелка ↓ выбирает вторую
и сбрасывает поиск; пустая вкладка «Отвечают» отличается от потери подписки, щелчок по
«Все» показывает ровно один обычный сервер второй подписки с нулём ответов; при свежем,
старом, отсутствующем и снова свежем замере — 1/0/0/1 строк; мобильная запись заменяет
обычную (обычная строка исчезает), выбор сохраняется, 0 POST. REPACK/PREFIX: R4
`d26f2038…` (2 232 428 Б, sidecar `cc11330e…`, манифест 636); два временных префикса,
модули до/после совпали; `IMPORTS=PREFIX` во всех фазах. Поставляемое дерево R4 и рабочий
шлюз не менялись. Гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`), образ не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-filter-refresh-2026-12-30-d922e198` |
| task_sha / task_sha256 | `22e39a9bcdaaa14b6a483d65b30b5a75dd2d1ee5` / `40ed169983c810d8adfc9d438440b8a677dadaab3fecd06207a8c83af70d4b54` |
| candidate / candidate_sha | `d922e198b1f341eff357be49e0a46b0bc986be4d` / `d922e198b1f341eff357be49e0a46b0bc986be4d` |
| parent | `148a9ce89c691594c3ed4e75352d3b4af235d04a` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-filter-refresh-20261230` / `8549fb4f06495925f20deb5d655f3b87428091de13a247eeaeb165154e5dc774` |
| candidate_tar / parent_tar | `c651806641b399761b26593bc1b4b0929f4d964b095ad43b94a0353483b8e0fc` / `19e1cb28d2ac8ea4155bbaf74520116624ba59cde3a9feffec6acc9ff5e6e131` |
| files / control.tar | `c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` |
| dashboard.py / old-dashboard.py | `5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6` / `5a3223e26388e92cdcd67de2f07ca9f24015fcfae03801b1897367fe4f4d61a6` |
| prefix.py (driver) / pipeline.py | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` / `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` |
| old-pipeline.py / gui | `fee07b5520fbac37dc90604b3bd9dca3cdf0805beb940ede590f64aaaec00f9a` / `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` |
| delta / names | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `1fee08790136d649c134cf5d7ad6d41c5fc7d393` / `658a4bb51fdd1229cc787ed8be8c77727826922c1b0092ee0db8f658fe847c76` / `2383f2fa34f3b0ea64b2b5e0d402f0313ca38e170830a5953fb40ac0d45b1b4d` |
| baseline v0.2.0 / R4 / sidecar | `ae5c6b30…` (2 210 773 Б) / `d26f2038…` (2 232 428 Б) / `cc11330e…` |
| Время | `started_at_utc=2026-12-30T12:52:30Z`, VM `13:12:35–13:28:36Z`, гость `13:14:42–13:28:22Z`, `finished_at_utc=2026-12-30T13:30:16Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `d922e198…`; изменён
  только `tests/test_subscription_pipeline.py` (+74 строки — четыре новых сценария);
  поставляемое дерево R4 не менялось (`delta` — 7 файлов R2→R4, `names` — 39, сверка с
  `bd7db509…` и `71c85e43…` — без отличий); бандл, архивы, прежние отчёты (`1fee0879…`,
  `268e1fc0…`, `b65a56b1…`) сверены.
- **INPUTS=PASS:** 15 входов — `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `c6518066…`,
  `parent.tar` `19e1cb28…`, `control.tar` `fc95fc4d…`, `dashboard.py` и
  `old-dashboard.py` `5a3223e2…`, `old-pipeline.py` `fee07b55…`, `pipeline.py`
  `5b49c59c…`, `prefix.py` `abe6c420…`, `gui` `42f64410…`, `delta` `eee1e64b…`, `names`
  `5c363e68…`, `prior.xml` `5f64b109…`, `prior-PANEL_STATE.xml` `118ee1ed…`,
  `prior-X11.xml` `f7b9611c…`; `sources.sha256` `d1b7d1e3…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none` (только `lo`), вход только для чтения, отдельный носитель
  результатов, без общих каталогов; `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; расхождений с
  принятыми проверками нет; Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1.
- **REPACK=PASS:** из v0.2.0 собран R4 `d26f2038…` (2 232 428 Б), sidecar `cc11330e…`;
  `MANIFEST=MATCH FILES=636`.
- **PREFIX=PASS (два временных префикса):** `reference` (из parent, старые тесты) и `r4`
  (из candidate, новые тесты) — оба `PREFIX=PASS`, `MANIFEST=MATCH FILES=636`; модули
  `reference`/`r4` до и после совпали побайтно (SHA-256 `56561630…`): `watch/panel.py`
  `957bbe00…`, `gui/listing.py` `df40dc03…`, `gui/pages.py` `d7cd319b…`, `watch/status.py`
  `85b7aa26…` (R4), `_desktop/vpn_ui/xgw/backend.py` `203c7943…`, `catalog.py` `c87938a3…`,
  `overview.py` `81e54496…`, `sidebar.py` `9714079c…`; `IMPORTS=PREFIX` во всех фазах.

## Фазы и контрольная серия

| Фаза | Результат | Итог |
| --- | --- | --- |
| BASELINE (parent, старые тесты) | **8 passed** (55,71 с) | PASS |
| BASELINE_X11 (parent, старые тесты, xcb) | **14 passed** (77,44 с) | PASS |
| PANEL_STATE | **12 passed** (92,42 с) | PASS |
| X11 | **18 passed** (120,40 с) | PASS |
| DASHBOARD | **112 passed** (272,12 с) | PASS |
| PANEL | **4 passed** (10,89 с) | PASS |
| CONTRACT | **CONTRACT=PASS UNIQUE=128 PANEL_STATE=12 X11=18 PRESERVED=124 ADDED=4** | PASS |

- `steps.log`: все шесть фаз `RC=0`; `C_RC=0`.
- **PRIOR_PANEL_STATE=PASS 8** и **PRIOR_X11=PASS 14**: прежние XML доступны и совпали с
  `BASELINE`/`BASELINE_X11` по ключам (8 и 14); `BASELINE PRESERVED 8 ADDED 4`,
  `BASELINE_X11 PRESERVED 14 ADDED 4`; `PRIOR_XML=PASS 112/112`.
- **Новые сценарии (4):** `test_second_subscription_survives_filter_and_refresh[stale-countries]`,
  `[stale-subscriptions]`, `[waiting-countries]`, `[waiting-subscriptions]`; входят в
  `PANEL_STATE` (12) и `X11` (18), отсутствуют в `BASELINE` (8) и `BASELINE_X11` (14).
- **Множества:** `unique = DASHBOARD 112 ∪ PANEL 4 ∪ PANEL_STATE 12 ∪ X11 18` = **128**;
  без новых = 124; `PANEL_STATE − BASELINE` = 4 (ровно новые); `X11 − BASELINE_X11` = 4;
  `BASELINE_X11 − BASELINE` = 6 прежних picker-тестов из `DASHBOARD`.
- **Проверенное поведение:** временный конфиг из трёх записей (скрытая — только в
  отдельном списке), две действующие в исходном порядке; первая — 125 обычных серверов и
  15 свежих ответов; вторая — один сервер, при старом замере/ожидании доступна с нулём
  ответов, при свежем — одна строка; поиск `NL` у первой подписки, ↓ выбирает вторую и
  сбрасывает поиск; проверяются имя, позиция `2/2`, обе строки и видимость; пустая вкладка
  «Отвечают» показывает подсказку про «Все», щелчок по «Все» открывает один обычный сервер
  второй подписки с нулём ответов; обратный переход на «Отвечают»; четыре состояния
  подряд — 1/0/0/1 строк; мобильная запись заменяет обычную (обычная строка исчезает),
  после возврата обычного сервера — снова одна строка; выбор второй подписки сохраняется,
  0 POST. Управляющих запросов нет; HTTP-сервер не запускался.

## Замечание к карточке

В блоке C карточки у here-document `<<'PY'` отсутствовала закрывающая строка `PY` перед
`sha256sum "$out"/*.xml …`: Python получал `sha256sum` как код и падал с `SyntaxError`,
поэтому `contract-check.log` оставался пустым при всех успешных фазах (первый прогон:
все 6 фаз `RC=0`, но `C_RC=1`). Локально в `C1.sh` добавлена только строка `PY` перед
`sha256sum` (ни тесты, ни проверки, ни пины не менялись); контракт-проверка подтвердила
`CONTRACT=PASS` и на первом прогоне, после чего выполнен полный повторный прогон в чистой
VM: `C_RC=0`, `contract-check.log` заполнен, все фазы прошли. Результаты второго прогона
приведены выше.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов (180 МБ), новый instance-id;
  `C_RC=0`, `GUEST_INNER_RC=0`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=961`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; образ
  `56c6af44…` не изменён. XML и журналы сохранены приватно; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS`, `PREFIX=PASS` (оба префикса), `IMPORTS=PREFIX`, `BASELINE=PASS` 8/8,
`BASELINE_X11=PASS` 14/14, `PANEL_STATE=PASS` 12/12, `X11=PASS` 18/18,
`DASHBOARD=PASS` 112/112, `PANEL=PASS` 4/4, `PRIOR_XML=PASS` 112/112,
`PRIOR_PANEL_STATE=PASS` 8/8, `PRIOR_X11=PASS` 14/14, `CONTRACT=PASS` (`UNIQUE=128`,
`PRESERVED=124`, `ADDED=4`), `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
Четыре новых сценария подтверждают, что вторая подписка без свежих ответов не теряется,
пустая вкладка «Отвечают» отличается от отсутствия подписки, старые строки не попадают в
соседний каталог, мобильная запись заменяет обычную, выбор сохраняется; поставляемое
дерево R4 и рабочий шлюз не менялись. `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приёмка архива
на рабочем шлюзе требует отдельного решения владельца.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `d1b7d1e30f88c4ff9609e8685a335cc62fb8014dd3e3a1191b372891df1884f6` |
| R4-архив / sidecar / `archives.sha256` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `ff658089c08a9dceb1911e1c631d4f083f27f160b5fa39dd7381c580c4a4ee60` |
| `BASELINE.xml` / `BASELINE_X11.xml` | `0b3e0fc66baa4dff84a3367caf6ee6fc425ca8a362160935d498314a0149d25b` / `bb3cec86ac93d6bfcf93ef3d49704d598b2a3ad9de3701b0b7b9ca49a3278fc2` |
| `PANEL_STATE.xml` / `X11.xml` / `DASHBOARD.xml` / `PANEL.xml` | `52678d65fc51af46b1c98209df80b9d82ceb1f0ef48b2000d8b2ee2c28c0288e` / `8bcd7b39802771f4e75098f2ee79138be02e3c281a7f315040dc9663d0e863b8` / `9d632707905cdbba532a43616b71c69101f5dbc317f6e844ef4a379df6c2ee7d` / `e7f9617947ffb8b9fca1ad0aaab551f057ab0a97426b53fce343939d220b289c` |
| `BASELINE.log` / `BASELINE_X11.log` | `e5bc948dc2b53a83d76290c07c806834cfd3f30fb12c17bd9a90984f85f5d981` / `6604d017292b6252c358dfeb2e41d2a7c96625c86ad7b7b45dd276acb16e9e0b` |
| `PANEL_STATE.log` / `X11.log` / `DASHBOARD.log` / `PANEL.log` | `943ec2159162f706778a8ca7e0b30a66d3d73c5a4eaadff1ab18ec3778e6ca9b` / `389435b4a5f0483828e760d87e25181bc0e9a33bc55b4a10868ebae836a70654` / `b48271b207531c038784b6be8e6583fde2ee9a7585f34038407ae2735ae6a4d7` / `dd419416166b003b481c453b09397f00e28817e124bff1d63ed37d2d81032dc6` |
| `reference-modules-before/after` и `r4-modules-before/after` | все четыре: `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `reference-stage.log` / `r4-stage.log` / `REPACK.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `405617d763448b82941f55624d93807677b779ef7782536d45c8000d5908fd31` |
| `steps.log` / `contract-check.log` / `C.log` | `f27bb9009bf7b0882feaa98089db9fa1d3b4f2e73c13d801843bf1098f28a4a0` / `23bdf6a5151b27edaf32eab755ba4cd5de4fa0bd78c0f070b7d305c5df9908ec` / `ee3b8149f82e2c9c9ab403e4dad30e4b9588796b6ef16bce823e503d006b0591` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `8292925c6b7a81ce44fbc28388676e66720039fbbfd209c943491db1aaeba4f6` / `0e092e9fc159110189f1d7ed9c2b13705a55e0cdaceb09f09b0c10481d3904fd` / `dbddc1febd48b92d87c0dcd62aa6894bdd65b61a32b9e84e098208d86fa81ba6` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
