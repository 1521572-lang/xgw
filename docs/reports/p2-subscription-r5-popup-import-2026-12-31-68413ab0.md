# ThinkCentre · P2 · Восстановление проверки выбора подписки из данных панели (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM на одном архиве R5: **REPRO** на родителе
воспроизвёл сбой сбора (`0 collected, 1 error`, RC=2, `ImportError: cannot import name
'_click_second_subscription'` в `tests/test_subscription_pipeline.py:8`, XML — отдельная
запись ошибки); **исправленный кандидат**: **PANEL_STATE 12/12** (98,11 с), **DASHBOARD
136/136** (328,00 с), **X11 42/42** (210,18 с); `CONTROL` на R4 — 12 ожидаемых отказов
(34,63 с). В обоих режимах по **8 записей `popup_choice`** и по **6 `popup_retry`**
(`RETRY=PASS PHASE=DASHBOARD/X11 CHOICES=8 CANCELLED=6 REPEATED=6`); свойства DASHBOARD
совпали с `blocked-DASHBOARD.xml` (`BLOCKED_DASHBOARD=MATCH KEYS=136 CHOICES=8 RETRIES=6`).
Прежние ключи: **PRIOR_DASHBOARD 136/136, PRIOR_X11 42/42, PRIOR_PANEL_STATE 12/12**.
`CONTRACT=PASS DASHBOARD=136 PANEL_STATE=12 X11=42 UNIQUE=148`; `PRESS=PASS MOUSE=6
KEYBOARD=6 X11=12 CONTROL=12`; `POPUP=PASS MOUSE=4 KEYBOARD=4 X11=8`. `DELTA_R4` 766/1;
`PREFIX=PASS` для `r4`/`repro`/`r5` (`repro == r5`), `IMPORTS=PREFIX`. `SHUTDOWN=PASS`
(`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз не затронут; 0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-r5-popup-import-2026-12-31-68413ab0` |
| task_sha / task_sha256 | `dd3b43f640f4eae5f01921fcedc2df84690338b9` / `509d3296ad6fe3142e294a1ae394befa571bb8f5d3d0d4243ab2f5fcd63c6d32` |
| candidate / candidate_sha | `68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc` / `68413ab02fe1dd2b84887eb2c335c1ad3e37bbfc` |
| parent | `dcdaabedfb40fcbdb655c62d82115b24345db772` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-popup-import-20261231` / `d93c26585b1439704e757ffb93e289151c82cd3295c64b15f33934c37af86e4c` |
| candidate_tar / parent_tar / files | `426eeab4…` / `9b76dfea…` / `c52e6480…` |
| dashboard / parent_dashboard | `fbdf8067…` / `fbdf8067…` (не менялся) |
| pipeline / parent_pipeline | `8248057b…` / `5b49c59c…` |
| driver / exporter | `abe6c420…` / `644126c0…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior report (MD/JSON) | `d8ea4a1295a0ebef13eafd2eeaf86513cb0df4fa` / `e35d63be…` / `a0c6574e…` |
| blocked-DASHBOARD.xml | `38cb19349f892a76a2830a3b8d743b76250bd5291d54ae5124543102f949543e` |
| prior Qt XML DASHBOARD / X11 / PANEL_STATE | `59c0da84…` / `918649b9…` / `8dce8121…` |
| ancestry.txt SHA-256 | `b0cef425419be8edd87b47e8e5f5525913cec334f0a7a55a4dac0e282dcbd237` |
| Время | `started_at_utc=2026-12-31T07:52:30Z`, VM `07:53:32–08:11:14Z` (1062 с), гость `07:55:47–08:11:00Z`, `finished_at_utc=2026-12-31T08:14:27Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `68413ab0…`; от цели `0←131`, от R2-основы — `0←71`; бандл `d93c2658…` проверен, один
  head, родитель подтверждён. Изменён только `tests/test_subscription_pipeline.py`
  (`5b49c59c…` → `8248057b…`): импорт и вызов заменены на `_click_subscription(picker, qapp,
  source="sub:backup")`, добавлена проверка `itemData(0)=sub:main`, `itemData(1)=sub:backup`;
  `test_vpn_ui_dashboard.py` не менялся (`fbdf8067…`); поставка R5 не менялась.
- **ANCESTRY=PASS:** `popup 195e5704… 129 69`; `retry dcdaabed… 130 70`;
  `import 68413ab0… 131 71` (SHA-256 `b0cef425…`).
- **INPUTS=PASS:** `sources.sha256` — **13 строк**, всего файлов с ним **14**; SHA-256
  `74bdfc787e52cd0ae1d374f0e9af42844295afa8148f5672e9a830747901bba4`. Входы:
  `candidate.tar` `426eeab4…`, `parent.tar` `9b76dfea…`, `candidate.tar.gz` `d2024c2c…`,
  `candidate.sha256` `6cb70bbf…`, `reference.tar.gz` `d26f2038…`, `reference.sha256`
  `cc11330e…1599`, `delta`, `delta4`, `names`, `prior-DASHBOARD.xml` `59c0da84…`,
  `prior-X11.xml` `918649b9…`, `prior-PANEL_STATE.xml` `8dce8121…`,
  `blocked-DASHBOARD.xml` `38cb1934…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (R4) | **12 failed** (34,63 с): `missing second subscription button`; ожидаемо | 1 |
| REPRO (родитель, collect-only) | **0 collected, 1 error** (13,57 с): `_click_second_subscription` на строке 8; ожидаемо | 2 |
| PANEL_STATE | **12 passed** (98,11 с) | 0 |
| DASHBOARD | **136 passed** (328,00 с) | 0 |
| X11 | **42 passed** (210,18 с) | 0 |

- `steps.log`: `CONTROL RC=1`, `REPRO RC=2`, `PANEL_STATE RC=0`, `DASHBOARD RC=0`,
  `X11 RC=0`; `IMPORTS=PREFIX` во всех фазах.
- **REPRO:** в `REPRO.log` — `ImportError: cannot import name '_click_second_subscription'
  from 'test_vpn_ui_dashboard'` и ссылка `tests/test_subscription_pipeline.py:8`; в
  `REPRO.xml` ровно 1 error-запись (`collection failure`), без тестовых случаев; журнал
  PANEL_STATE/X11 не содержит старого имени.
- **PANEL_STATE 12:** 8 случаев `test_panel_state_reaches_second_subscription` (`live`,
  `stale`, `waiting`, `mobile` × мышь/клавиатура) и 4 случая
  `test_second_subscription_survives_filter_and_refresh` (`stale`/`waiting` ×
  `countries`/`subscriptions`).
- **PRIOR:** `DASHBOARD 136/136`, `X11 42/42`, `PANEL_STATE 12/12` — полное совпадение
  ключей с XML отчёта `036f9cd4…`; все прежние случаи passed.

## POPUP: 8 `popup_choice` и 6 `popup_retry` в каждом режиме (JUnit VM)

Таблица одинакова для DASHBOARD и X11 (мышь и пробел дают идентичные значения):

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

- **`details`**: `activated=["sub:backup"]`, popup закрыт, `source=sub:backup`, поиск
  очищен, `row=index=1`; повтора нет.
- **`reorder`**: выбор отменён (`activated=[]`, popup открыт, `source=sub:primary`,
  `search="NL"`, `row=index=1`); `popup_retry` выбирает `sub:backup` (`row=index=0`,
  popup закрыт, поиск очищен).
- **`replacement`**: отмена (`activated=[]`, `source=sub:primary`, `search="NL"`,
  `row=index=0`); `popup_retry` выбирает `sub:new` (`row=index=1`, поиск очищен).
- **`hidden`**: отмена (`source=sub:primary`, `search="NL"`, `row=index=0`); состояние
  восстановлено, `popup_retry` выбирает `sub:backup` (`row=index=1`, поиск очищен).
- В каждом режиме: **8 выборов**, **6 отмен** (`reorder`, `replacement`, `hidden` × 2
  способа), **6 успешных повторов**; `details` подтверждает выбор без повтора; 0 POST.
  Свойства DASHBOARD совпали с `blocked-DASHBOARD.xml` (оба режима и все 6 повторов).

## Архивы, префиксы и SHUTDOWN

- **DELTA_R4=PASS:** 766/1. **PREFIX=PASS:** `r4` (`d26f2038…`), `repro` (R5 + родительский
  тест), `r5` (R5 + исправленный тест); `MANIFEST=MATCH FILES=636`; модули до/после
  совпали: `r4` `56561630…`, `repro` и `r5` `2a8c3c4d…` (`repro == r5`); `r4` отличается
  только `sidebar.py` (`9714079c…` → `a835b2d5…`); `IMPORTS=PREFIX`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1062`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5IMPORT_INNER_RC=0`,
  `R5IMPORT_END_UTC=08:11:00Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Локальные поправки/первое отклонение:** отсутствуют — A, B, C и D выполнены как в
  карточке; `first_failure=null`. Ожидаемый отказ REPRO — не дефект стенда, а
  воспроизведение ошибки родителя.
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб/nspawn/установки
  на шлюзе. Рабочий шлюз остаётся на R2: `DIRECTORY=NOT_RECHECKED`,
  `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
  `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
  `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
  `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (129/69, 130/70, 131/71),
`INPUTS=PASS` (13 строк, 14 файлов), `ENVIRONMENT=PASS`, `DELTA_R4=PASS`, `PREFIX=PASS`,
`CONTROL=PASS` (12/12 ожидаемых отказов R4), `REPRO=PASS` (ожидаемая ошибка сбора
родителя), `PANEL_STATE=PASS` 12/12, `DASHBOARD=PASS` 136/136, `X11=PASS` 42/42,
`PRESS=PASS` (6+6), `POPUP=PASS` (4+4), `RETRY=PASS` (по 6 повторов в каждом режиме),
`PRIOR_DASHBOARD=PASS` 136/136, `PRIOR_X11=PASS` 42/42, `PRIOR_PANEL_STATE=PASS` 12/12,
`BLOCKED_DASHBOARD=PASS` (136/8/6), `CONTRACT=PASS` (`UNIQUE=148`), `SHUTDOWN=PASS`,
**`OVERALL=PASS`**. Исправление импорта восстановило PANEL_STATE и X11: ошибка родителя
воспроизведена, исправленный тест проходит все 136/12/42 случая и в обоих режимах
подтверждает 8 выборов, 6 отмен и 6 успешных повторов; ключи и свойства совпали с прежними
XML и `blocked-DASHBOARD.xml`. Установка R5 на рабочий шлюз требует отдельного решения
владельца, новой строгой проверки и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `blocked-DASHBOARD.xml` | `38cb19349f892a76a2830a3b8d743b76250bd5291d54ae5124543102f949543e` |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `426eeab45e059835e60e020fc23a616277d5338c4ee13f1830dfdcbe6ed95774` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `9b76dfea242455803e59cf8457bb84711b88040901d5c114240bc7c791d291b8` |
| `prior-DASHBOARD.xml` | `59c0da841c37776ede559e5f39444e868f68f42ac2264c95373c637144fde426` |
| `prior-PANEL_STATE.xml` | `8dce81210042daa41b0ef9b2dea20ac0469e4b4c718d223998230b89eb63a24a` |
| `prior-X11.xml` | `918649b9b579464911869ab46af8a181d781d1d20fd15aec8dfe716360211bed` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 23 выхода и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `6f561cbd570793db3828ed5bca1b5b1a24a7bf40525aca86084e76b31a33d09d` |
| `CONTROL.xml` | `9923f94625ca399fb371268aa405f0f8e182b76ef635915f55bc926b7c2aac19` |
| `DASHBOARD.log` | `8a2c81b2ce96c7e67fdf2a525ec569997a5b81481ab89e4b26d5551af7b9b043` |
| `DASHBOARD.xml` | `bf1d2cb6c5854cb528440657e6c8d2c87c33b61b285d2b79a4ae53d316fd43da` |
| `PANEL_STATE.log` | `4b755ad32e2f75bae5211dab3509d040c9a1a1f91bca4ab1cd7dfcc840a49beb` |
| `PANEL_STATE.xml` | `94b38bbc8ee5d4ab0f5ab645d38543ca64fe0768c643032a190669dde6183567` |
| `REPRO.log` | `c227c061060ba8a7bf765a2673ec0b4fe714762a5fd96047d101f149d9ef6848` |
| `REPRO.xml` | `a30100bbe801b88878088d6600e6ce3f975f27b59e8dd1c194b7207eaeecf909` |
| `X11.log` | `468c29ba54ffee2ea2371fbc37baab37a54952f7fe474476f8d579ac5d440df9` |
| `X11.xml` | `dcf75210c8817e917bb12998880c01f413963cbc0854ea21aec67c4be4bb62b2` |
| `contract-check.log` | `bc629f93b826e647d2549ec4f53688c03da3be28134369a5cf3f92c4c3b00a47` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `r4-modules-after.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-modules-before.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `r5-modules-after.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-modules-before.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `repro-modules-after.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `repro-modules-before.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `repro-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `steps.log` | `c8e872652bbae94f72e9fb58b6d1c079ea4ca273dbe91fab23ef8f33d567e67d` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `74bdfc787e52cd0ae1d374f0e9af42844295afa8148f5672e9a830747901bba4` / `b0cef425419be8edd87b47e8e5f5525913cec334f0a7a55a4dac0e282dcbd237` |
| `A.log` / `B.log` / `vm-serial.log` | `d939a621a61c86d42e8bf85db4e6ef0ee6d2b2eb04371a52514202e8b0f18f34` / `58aa51ded2589d7a984e77b338e093262195c60655f2f5a790cf464bca3d5f06` / `5d8988991bfd6abb6dd035208d2f04a8e750d524de8273f6fb2f307d114acf47` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `dd7948f8fb8a8d27fe211249f423ab718d919b5513db6a031d233e1f38f6a7c3` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `7e6096c3df30680a4e1423639b5a4ad8d67846ef1089c44b58b783a1f441cc34` |
| `test_subscription_pipeline.py` (кандидат / родитель) | `8248057b6bf76055c1c4c48703e4c189d1f75717ec575ed7799e90bfc697b8ce` / `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` |
| `test_vpn_ui_dashboard.py` | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний отчёт MD / JSON | `e35d63be7becf52b6e9e7ac68b1a824fd0c3fe3a064390ddcb3aa65535b66620` / `a0c6574e6566afc6126c2fba904cfe4f831f6c86edfbe00d7ca04cde79de2d8f` |
