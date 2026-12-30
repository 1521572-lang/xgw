# ThinkCentre · P1 · Цепочка панель → JSON → окно Qt на R4 (итог: BLOCKED — несовпадение `sub:main`/`sub:primary`)

**Итог: BLOCKED.** В одноразовой офлайн-VM Qt подтверждены: **PIN, входы, образ, окружение,
REPACK/PREFIX** (R4 `d26f2038…`, 2 232 428 Б, sidecar `cc11330e…`, манифест 636,
`PREFIX=PASS`, модули до/после совпали), **DASHBOARD 112/112, PANEL 4/4, PRIOR_XML 112/112
по ключам**, импорты `IMPORTS=PREFIX`, 124 уникальных идентификатора, клавиатурные
сценарии нового `test_panel_state_reaches_second_subscription` (4/4) проходят. Однако
**мышиные сценарии нового теста падают**: `PANEL_STATE` — **4 failed, 4 passed**;
`X11` — **4 failed, 10 passed**. Причина одна: новый тест формирует панель с именем
основной подписки **«main»** (`sub:main`), а переиспользуемый помощник
`_click_second_subscription` из `tests/test_vpn_ui_dashboard.py` жёстко ожидает
**`sub:primary`** и падает на `assert index.data(UserRole) == source` (`sub:main` !=
`sub:primary`) ещё до клика. `contract-check` остановился на проверке `steps.log`;
`C_RC=1`. Это дефект интеграции нового теста с общим помощником, а не поставки:
поставляемое дерево R4 не менялось, модули из архива совпали до/после. Рабочий шлюз
исключён: `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-state-qt-2026-12-30-d8f68588` |
| task_sha / task_sha256 | `e6443053e0530689a779ea62c78259ae192edc75` / `a323fa210c1777d923f921968ed0bc1f5ee427f54942d7bdfa0f05b5e02d0301` |
| candidate / parent | `d8f685889c97872b7f3563e0e6a33a440b173518` / `8291158c2c0127573a74254b724a433c3f3f93f4` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-state-qt-20261230` / `bf383f914e163e0cf4b8198fbe424ef0f8142da5628972f4d6813c1afc6b6ebc` |
| candidate_tar / parent_tar | `c4a1173d15684b35238964e446af9300ae930d9c0a8406f3415e53126ecae273` / `3bd1fcf9749ede6ffe637beee7a042847875c5c7bc09b42df27dc139ccdb68c1` |
| files / control.tar / dashboard.py | `2a44a7fccbb0f02fcb08f303394ba6c57c76a23fb6f81f122507c20d21528edb` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` / `d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4` |
| prefix.py (driver) / pipeline.py | `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` / `8a2bbe77992a41b0c12b1551eafcf7cfed0fbd7c88ad4a9ce9e9d2de22bcab62` |
| gui / delta / names | `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` / `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `b65a56b1ff87e5195d348e187912b7f514fbc744` / `65d0a109ff5bdbf282eb3ac359491d0411c9fd85ec8dd5232d002ec878123ba3` / `89e00c0923cac42c3ea3f80b96fcc2b38293a62a27d5996ad1fce05a518269bb` |
| baseline v0.2.0 / R4 / sidecar | `ae5c6b30…` (2 210 773 Б) / `d26f2038…` (2 232 428 Б) / `cc11330e…` |
| Время | `started_at_utc=2026-12-30T09:42:30Z`, VM `09:45:15–09:55:57Z`, гость `09:47:22–09:55:45Z`, `finished_at_utc=2026-12-30T10:01:20Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `d8f68588…`; изменены
  только `docs/helpers/release_subscription_prefix.py` и
  `tests/test_subscription_pipeline.py`; поставляемое дерево R4 не менялось (`delta` — 7
  файлов R2→R4, `names` — 39, сверка с `bd7db509…` и `71c85e43…` — без отличий); бандл,
  архивы, прежние отчёты (`b65a56b1…`, `113606bf…`, `2089e0c7…`) сверены. Пины `dashboard.py`
  `d26e7164…`, `gui` `42f64410…`, `prefix.py` `abe6c420…`, `pipeline.py` `8a2bbe77…`
  совпали. **Примечание к карточке:** в блоке A команда `cd "$pin"` стоит до `git show` и
  `git diff --exit-code`, из-за чего в исходном виде блок падает с `not a git repository`;
  PIN выполнен с переносом `cd "$pin"` после git-проверок (пины и проверки — без
  изменений).
- **INPUTS=PASS:** 11 входов — `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `c4a1173d…`,
  `parent.tar` `3bd1fcf9…`, `control.tar` `fc95fc4d…`, `dashboard.py` `d26e7164…`,
  `gui` `42f64410…`, `delta` `eee1e64b…`, `names` `5c363e68…`, `pipeline.py` `8a2bbe77…`,
  `prefix.py` `abe6c420…`, `prior.xml` `18aab4ba…`; `sources.sha256` `2f9aba42…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none`, вход только для чтения, отдельный носитель результатов, без общих
  каталогов; `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; Python 3.12.3,
  pytest 8.4.2, PyQt6 6.6.1; расхождений с принятыми проверками нет.
- **REPACK=PASS:** из v0.2.0 собран R4 `d26f2038…` (2 232 428 Б), sidecar `cc11330e…`;
  `r4-stage.log`: `PREFIX=PASS`, `MANIFEST=MATCH FILES=636`.
- **PREFIX=PASS / модули до и после:** установленный временный префикс собран из архива R4;
  `r4-modules-before.sha256` и `r4-modules-after.sha256` совпали побайтно (SHA-256
  `56561630…`): `watch/panel.py` `957bbe00…`, `gui/listing.py` `df40dc03…`,
  `gui/pages.py` `d7cd319b…`, `watch/status.py` `85b7aa26…` (R4),
  `_desktop/vpn_ui/xgw/backend.py` `203c7943…`, `catalog.py` `c87938a3…`,
  `overview.py` `81e54496…`, `sidebar.py` `9714079c…`. Все четыре фазы импортировали
  модули из префикса (`IMPORTS=PREFIX`).

## Фазы

| Фаза | Результат | Итог |
| --- | --- | --- |
| PANEL_STATE | **4 failed, 4 passed** (56,90 с): клавиатурные 4/4, мышиные 4/4 падают | **FAIL** |
| X11 | **4 failed, 10 passed** (83,39 с): те же 4 мышиных + 6 прежних picker-тестов | **FAIL** |
| DASHBOARD | **112 passed** (235,53 с) | PASS |
| PANEL | **4 passed** (11,28 с) | PASS |
| PRIOR_XML | `18aab4ba…` доступен; 112 ключей совпали с `DASHBOARD`, все `passed` | PASS |
| CONTRACT | **FAIL**: `contract-check` остановился на `steps` (PANEL_STATE/X11 RC=1), `contract-check.log` пуст | **FAIL** |

- `steps.log`: `PANEL_STATE RC=1`, `X11 RC=1`, `DASHBOARD RC=0`, `PANEL RC=0`; `C_RC=1`.
- **Первое расхождение (одинаково в PANEL_STATE и X11):**
  `tests/test_subscription_pipeline.py:88` → `_click_second_subscription(picker, qapp)` →
  `tests/test_vpn_ui_dashboard.py:343` `hover(0, "sub:primary")` →
  `tests/test_vpn_ui_dashboard.py:335` `assert index.data(UserRole) == source`:
  фактически `sub:main`, ожидается `sub:primary` (все 4 мышиных случая: `live`, `stale`,
  `waiting`, `mobile`). Клавиатурные `[*-keyboard]` проходят: `selected == [1]`,
  `2/2 · backup`, строки второй подписки, сохранение выбора и отсутствие POST
  подтверждены.
- **Причина:** новый тест создаёт синтетическую панель с подпиской `main` (`sub:main`), а
  общий помощник `_click_second_subscription` из неизменённого `dashboard.py` жёстко
  ищет `sub:primary`; до клика дело не доходит. Это дефект нового теста/интеграции с
  помощником, а не поставки: клавиатурные сценарии и все 112/4 прежних теста проходят,
  модули из архива совпали, `delta`/`names` не менялись.
- **Множества:** `PANEL_STATE` 8 (новые `test_panel_state_reaches_second_subscription`
  `[live/stale/waiting/mobile × keyboard/mouse]`), `X11` 14 = 8 новых + 6 прежних
  `test_subscription_input_reaches_second_catalog`; `PANEL_STATE ⊆ X11` по ключам;
  `X11 − PANEL_STATE = 6` (все в `DASHBOARD`); объединение `DASHBOARD ∪ PANEL ∪
  PANEL_STATE ∪ X11` = **124** уникальных; `PANEL` 4 — тесты `test_panel.py`.
- **POST:** 0; фикстуры не зафиксировали управляющих запросов; реальный HTTP-сервер не
  запускался.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов (160 МБ), новый instance-id;
  `C_RC=1` (из-за PANEL_STATE/X11), `GUEST_INNER_RC=0` (скрипт завершился).
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=642`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; образ
  `56c6af44…` не изменён. XML и журналы сохранены приватно; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS`, `PREFIX=PASS`, `IMPORTS=PREFIX`, `DASHBOARD=PASS` 112/112,
`PANEL=PASS` 4/4, `PRIOR_XML=PASS` 112/112, **`PANEL_STATE=FAIL`** (4/8: все мышиные
падают на `sub:main` != `sub:primary`), **`X11=FAIL`** (10/14: те же 4 + 6 прежних
picker), **`CONTRACT=FAIL`** (останов на `steps`), `SHUTDOWN=PASS`, **`OVERALL=BLOCKED`**.
Клавиатурные сценарии новой цепочки «панель → JSON → окно Qt» работают; мышиные требуют
согласования имени источника (`main`/`primary`) между новым тестом и общим помощником.
Поставляемое дерево R4 и рабочий шлюз не менялись. `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`. Приёмка архива требует отдельного решения владельца.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `2f9aba429ddfcf5a4096d443c125e5ca0a3180efdb380e9c424325e14a9592d4` |
| R4-архив / sidecar / `archives.sha256` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `3bf0446f906c274c14ef7fd3d467de5efe1dbf6a1c10a7a83e317270933344d0` |
| `DASHBOARD.xml` / `PANEL.xml` / `PANEL_STATE.xml` / `X11.xml` | `f0bd50e823b8f06b4a74eeba923de2e5b3bf24cff4e4aedbae0b7afde9f268e9` / `2ede43131707d6e81388bef283f4cd08d8a513a94360ba665ac270aa663cb1ab` / `5ade44e15bfce69ea9df17d298ea897d53944b2654214245b025e14efb3551a4` / `851dafbe798e1c868cbb395ccc52f3004d213e1adb0d2ec72f2bec812d1dcbdd` |
| `DASHBOARD.log` / `PANEL.log` / `PANEL_STATE.log` / `X11.log` | `84acca0694fb628840000dc85145ed2fb0c16c80c7de4d74f8fd59ef28fa03c6` / `0b8873278893f40e37f64161749f7e6ef3ac2f64f91453a61917c28b82d2002b` / `a74ea07816b734201121edc0d7b4b23d04b69dd2ffa2e24c9722e9b6f7cbc16e` / `a5e9ecd28601a1c9801d0caa03421ba5d4958deaea61467565cac488eedfb2a7` |
| `r4-modules-before` / `after` / `r4-stage.log` / `REPACK.log` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` / `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` / `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` / `e5fe824f380d394ed1b4f2387cb8164865134e3875ff0062ab36930700c5d2b5` |
| `steps.log` / `contract-check.log` / `C.log` | `e0257dc57bb3abcc822e26d336b54b484280bf3eb23c6961e356318d07072273` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `9d56aef69747ba4249f59aa6ea9f207db35957543b2e4d2f1c0ec13fc5c2dfeb` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `1e8d53f4d8d7abf73f77c333bc1c903a4b005dfec0dfafe8147755e88b414303` / `e74667e075366dd60d9559bdc444878c91dbe4dfcb6237d38b2fb093217f47b4` / `368b66776ce016287b9be1f9bfec6adc0226a7cb1077ccd25489472a11ce0b5c` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
