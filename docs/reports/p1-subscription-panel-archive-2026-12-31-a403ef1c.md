# ThinkCentre · P1 · Две сборки R6 и проверка скрытых подписок из архива (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM собраны **два независимых Linux-архива R6**:
оба побайтно идентичны — **`4b76a9de…`**, **2 233 108 байт**, sidecar **`5d480635…`**
(`REPACK=PASS`); `DELTA_R4` — 766 элементов, изменён только `sidebar.py`; `DELTA_R6` — 766
элементов, изменён только `src/xgw/watch/panel.py`; `DELTA_R5` — 636 файлов, изменён только
`watch/panel.py`. **PANEL_IMPORT=PASS PHASES=4 CHECKS=8** — путь и SHA-256 импортированного
`xgw.watch.panel` проверены до и после каждого pytest (CONTROL: `957bbe00…` дважды;
PANEL_STATE/DASHBOARD/X11: `2c77c5a6…` дважды). На R6 из распакованного архива:
**HIDDEN=PASS CONTROL=7/1 FIXED=8 X11=8** (в R5 — 7 отказов и 1 успех
`withdrawn-complete`), **PANEL_STATE 38/38**, **DASHBOARD 136/136**, **X11 68/68**,
`CONTRACT=PASS DASHBOARD=136 PANEL_STATE=38 X11=68 UNIQUE=174`; прежние XML совпали
полностью по ключам и свойствам (`PRIOR_DASHBOARD` 136/136, `PRIOR_X11` 68/68,
`PRIOR_PANEL_STATE` 38/38); `PANEL_SWITCH` 18/18 на backend, `PRESS` 6+6, `POPUP` 4+4,
`RETRY` 6+6; 0 POST. `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз
не затронут. Оба R6-архива и sidecar сохранены локально для следующей проверки.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-panel-archive-2026-12-31-a403ef1c` |
| task_sha / task_sha256 | `4ae572f282da9ae1b75f0931ecc7b115b2f89e55` / `97c94e9e88ce5ce55cf0d9eb2733375a52b33c910015450e513155fc3373fb3c` |
| candidate / candidate_sha | `a403ef1c355bc9d479f0a18e4246342166754958` / `a403ef1c355bc9d479f0a18e4246342166754958` |
| parent | `392c53c7b7a6f36992337d1a9aff0b190c01f23a` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-panel-archive-20261231` / `ed5a073a55c6ccaa9be48d721b18fc86ba776a9e6e9772b53cfaf390f8320d5f` |
| candidate_tar / parent_tar / files | `24dfca6a…` / `e0a97f77…` / `1cfe9f84…` |
| dashboard / panel_py / pipeline | `fbdf8067…` / `f9162652…` / `4d493d43…` (parent тот же) |
| driver / parent_driver / exporter | `5f067c74…` / `4af408fc…` / `644126c0…` |
| delta / delta4 / delta5 / names | `f1fcd3e3…` / `a7019aef…` / `5d86c257…` / `5c363e68…` |
| watch/panel.py R5 / R6 | `957bbe00…` / `2c77c5a6…` |
| repack / build_release / baseline | `84121f59…` / `0b700c89…` / `ae5c6b30…` |
| R6 archive / sidecar / размер | **`4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48`** / **`5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849`** / **2 233 108 Б** |
| repeat archive / sidecar | те же `4b76a9de…` / `5d480635…` (побайтно совпали) |
| prior report (MD/JSON) | `cdeea4970c7f9ce50935acd301249f964c01f265` / `34a0e2cb…` / `92c5012b…` |
| prior XML DASHBOARD / X11 / PANEL_STATE | `a8b9a22b…` / `2bba0554…` / `6d2536f8…` |
| ancestry.txt SHA-256 | `63976483303195755d44ef331db8f7b3f5677182d34a0636779cec1a2bd12c10` |
| Время | `started_at_utc=2026-12-31T13:42:30Z`, VM `14:15:54–14:37:43Z` (1309 с), гость `14:17:54–14:37:29Z`, `finished_at_utc=2026-12-31T14:42:38Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `a403ef1c…`; от цели `0←135`, от R2-основы — `0←75`; бандл `ed5a073a…` проверен, один
  head, родитель подтверждён. Относительно родителя изменён только
  `docs/helpers/release_subscription_prefix.py` (`4af408fc…` → `5f067c74…`): в
  `check_imports`/`run` добавлена проверка пути и SHA-256 импортированного
  `xgw.watch.panel` до и после pytest; `src/xgw/watch/panel.py` и тесты уже были в
  родителе R5 и не менялись (`2c77c5a6…`, `4d493d43…`).
- **ANCESTRY=PASS:** `mobile 64192ac2… 133 73`; `hidden 392c53c7… 134 74`;
  `archive a403ef1c… 135 75` (SHA-256 `63976483…`).
- **INPUTS=PASS:** `sources.sha256` — **14 строк**, всего файлов с ним **15**; SHA-256
  `beb772303b6fd05dd127f3a0943b564e2b1ea98513775974b4be82f90acac118`. Входы:
  `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `24dfca6a…`, `parent.tar` `e0a97f77…`,
  `candidate.tar.gz` `d2024c2c…`, `candidate.sha256` `6cb70bbf…`, `reference.tar.gz`
  `d26f2038…`, `reference.sha256` `cc11330e…1599`, `delta`, `delta4`, `delta5`, `names`,
  `prior-DASHBOARD.xml` `a8b9a22b…`, `prior-X11.xml` `2bba0554…`,
  `prior-PANEL_STATE.xml` `6d2536f8…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## REPACK, дельты и префиксы

- **REPACK=PASS:** два независимых прогона `docs/helpers/release_repack.py` с baseline
  v0.2.0 `ae5c6b30…` (`repack` `84121f59…`, `build_release` `0b700c89…`) дали
  `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` **`4b76a9de…`**, 2 233 108 Б; `cmp` архивов и
  sidecar — совпадение; `sha256sum -c` sidecar — OK; sidecar SHA-256 `5d480635…`.
  Архивы и sidecar сохранены локально: `artifacts/r6-candidate/` и `artifacts/r6-repeat/`.
- **DELTA_R4=PASS:** R4→R5 — 766 элементов, изменение только `vpn_ui/xgw/sidebar.py`.
  **DELTA_R6=PASS:** R5→R6 — 766 элементов, изменение только `src/xgw/watch/panel.py`;
  `sha256sum -c` исходного R5-архива и R6-архива — OK.
- **DELTA_R5=PASS:** `DELTA_R5=PASS FILES=636 CHANGED=1 PATH=watch/panel.py` — в
  распакованных R5 и R6 (из архива) различается только `watch/panel.py`.
- **PREFIX=PASS:** `r5` (R5) и `updated` (R6 из архива) — по 636 файлов; списки девяти
  модулей до/после совпали: `r5` `d93e21dd…`, `updated` `8defa884…`, различие только
  `watch/panel.py` (`957bbe00…` → `2c77c5a6…`); в каждом префиксе проверены sidebar и
  соответствие installed/unpacked.
- **PANEL_IMPORT=PASS:** в каждом из четырёх журналов — ровно две строки
  `PANEL=PREFIX SHA256=…` (до и после pytest) и `IMPORTS=PREFIX`;
  CONTROL — `957bbe00…` ×2; PANEL_STATE/DASHBOARD/X11 — `2c77c5a6…` ×2; всего 8 проверок.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (R5, исходный) | **7 failed, 1 passed** (50,94 с); успех — `withdrawn-complete` | 1 |
| PANEL_STATE (R6 из архива) | **38 passed** (221,65 с): 30 прежних + 8 hidden | 0 |
| DASHBOARD | **136 passed** (328,99 с) | 0 |
| X11 | **68 passed** (333,25 с): 60 прежних + 8 hidden | 0 |

- `steps.log`: `CONTROL RC=1`, `PANEL_STATE RC=0`, `DASHBOARD RC=0`, `X11 RC=0`;
  `PANEL_IMPORT=PASS PHASES=4 CHECKS=8`; `CONTROL` = ровно 8 hidden-ключей.
- **PANEL_IMPORT** подтвердил, что во всех фазах импортировался именно установленный модуль
  панели с ожидаемым SHA-256 (до и после pytest), без подмены исходным деревом или системной
  копией.

## HIDDEN: 4 вида × полный/неполный каталог (R5 и R6)

| Вид / полнота | CONTROL (R5) | PANEL_STATE и X11 (R6) |
| --- | --- | --- |
| `live-complete` | FAIL: backup-строка в servers/picker (1/true/true) | PASS: 0/false/false; restored_visible=1 |
| `live-partial` | FAIL: backup-строка в servers/picker (1/true/true) | PASS: 0/false/false; restored_visible=1 |
| `withdrawn-complete` | PASS: строки нет (0/false/false); restored_visible=0 | PASS: 0/false/false; restored_visible=0 |
| `withdrawn-partial` | FAIL: backup-строка в servers/picker (1/true/true) | PASS: 0/false/false; restored_visible=1 |
| `mobile-complete` | FAIL: строки нет, mobile_refs=1 | PASS: mobile_refs=0; hidden_mobile=0, restored_mobile=1 |
| `mobile-partial` | FAIL: строки нет, mobile_refs=1 | PASS: mobile_refs=0; hidden_mobile=0, restored_mobile=1 |
| `shared-complete` | FAIL: mobile_refs=1, sources [main,backup] vs [main] | PASS: mobile_refs=0; hidden_mobile=1, restored_mobile=1 |
| `shared-partial` | FAIL: mobile_refs=1, sources [main,backup] vs [main] | PASS: mobile_refs=0; hidden_mobile=1, restored_mobile=1 |

- **R5 (CONTROL):** `live-complete`, `live-partial`, `withdrawn-partial` показывают
  backup-строку в `servers` и picker (`1/true/true`); `mobile-*` и `shared-*` оставляют
  `mobile_refs=1` в мобильной группе (`['backup']` или `['main','backup']` вместо `[main]`);
  `withdrawn-complete` проходит (0/false/false, `restored_visible=0`).
- **R6:** во всех 8 случаях `backup_rows=0`, `mobile_refs=0`, `in_picker=false`,
  `selected=false`; `hidden_sources=1`, `restored_sources=2`; `hidden_mobile=1` только у
  `shared`, `restored_mobile=1` у `mobile`/`shared`; после возврата видны обе подписки;
  `restored_visible=1` у `live-*` и `withdrawn-partial`, 0 у `withdrawn-complete`,
  `mobile-*`, `shared-*`. Восемь пар значений PANEL_STATE и X11 совпали между собой и с
  прежним XML.
- **Когда строка была видна:** на R5 — только `live-complete/partial`, `withdrawn-partial`
  (строка в picker); в `mobile-*`/`shared-*` строки не было, оставалась лишь ссылка в
  мобильной группе; `withdrawn-complete` строку не показывал. На R6 строк и ссылок нет ни в
  одном случае; общий мобильный сервер остаётся заблокированным; возврат обеих подписок
  происходит без правки каталога.

## POPUP/RETRY, PANEL_SWITCH and SHUTDOWN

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

- В каждом режиме 8 `popup_choice`, 6 отмен (`reorder`, `replacement`, `hidden` × 2),
  6 успешных `popup_retry`; `details` без повтора; 12 сценариев кнопки и 18 пар
  `panel_switch` (0/110/125 × live/mobile/withdrawn × мышь/пробел) совпали с прежними
  значениями; 0 POST.
- **PRIOR:** DASHBOARD 136/136, X11 68/68 (ключи и свойства, включая hidden/panel_switch/
  popup), PANEL_STATE 38/38 (ключи и свойства); все прежние случаи passed.
- **Локальная поправка:** в первом прогоне переменная `file` была перезаписана циклом
  проверки тестов, из-за чего финальная `sha256sum -c` искала
  `test_subscription_pipeline.py.sha256` и завершилась RC=1 уже после успешных фаз; локально
  использовано литеральное имя архива, полный повтор дал `C_RC=0` и 24 выхода. Первый
  прогон сохранён (`vm-serial-run1.log`). R6-архивы для локального сохранения
  воспроизведены на хосте тем же baseline/candidate/repack и совпали с VM по SHA-256 и
  sidecar (идентичные байты), так как каталоги сборки в `$pin` не входят в result-диск.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1309`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5ARCH_INNER_RC=0`,
  `R5ARCH_END_UTC=14:37:29Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы и неизвестное по R2:** только офлайн-VM и синтетические каталоги стенда R6;
  рабочий шлюз остаётся на R2 с одной подпиской, реальные сценарии на нём не проверялись.
  `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
  `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
  `update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
  `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не
  публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (133/73, 134/74, 135/75),
`INPUTS=PASS` (14 строк, 15 файлов), `ENVIRONMENT=PASS`, `REPACK=PASS` (две сборки
`4b76a9de…`, 2 233 108 Б, sidecar `5d480635…`), `DELTA_R4=PASS` (766/1, sidebar),
`DELTA_R6=PASS` (766/1, panel), `DELTA_R5=PASS` (636/1, panel), `PREFIX=PASS`,
`PANEL_IMPORT=PASS` (4 фазы, 8 проверок), `CONTROL=PASS` (7/1), `PANEL_STATE=PASS` 38/38,
`DASHBOARD=PASS` 136/136, `X11=PASS` 68/68, `HIDDEN=PASS` (R5 7/1 → R6 8/8 в обоих
backend), `PRESS=PASS` (6+6), `POPUP=PASS` (4+4), `RETRY=PASS` (6+6),
`PANEL_SWITCH=PASS` (18 на backend), `PRIOR_DASHBOARD=PASS` 136/136, `PRIOR_X11=PASS`
68/68, `PRIOR_PANEL_STATE=PASS` 38/38, `CONTRACT=PASS` (`UNIQUE=174`), `SHUTDOWN=PASS`,
**`OVERALL=PASS`**. R6 собран дважды побайтно одинаково, отличается от R5 только
`watch/panel.py`, импорт панели в каждой фазе подтверждён по пути и SHA-256 до и после
pytest; R6 из распакованного архива проходит все проверки скрытой подписки в обоих
режимах. Установка R6 на рабочий шлюз требует отдельного решения владельца, новой строгой
проверки и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `delta5` | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b` |
| `prior-DASHBOARD.xml` | `a8b9a22b87976664fd38b5d17e8e307365c028a27e6499a7b38a4d44027a689a` |
| `prior-PANEL_STATE.xml` | `6d2536f847db240edc72738cf6a778389681d2b11d6ce693236e515d7fb5726f` |
| `prior-X11.xml` | `2bba05542bd91853f47ed3ad3dac8e6b2253d89392a0d7c9431a44e54ba49b8e` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 24 выхода и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `7fc2b4b3eabd064255e94e4fa1c8ee6b0b0be4b7e3cf6b4103d2ee7f1e456256` |
| `CONTROL.xml` | `0ec1f5e1140e386b9c05036b099bd20a9e03f20dd67604d788a178282e0b84e7` |
| `DASHBOARD.log` | `c52db27404e13d1082146c7457d23958e3931bf7a445acb998d71387dc8ab91e` |
| `DASHBOARD.xml` | `87dd7909fc2fd7d294782d87a897a08cf45eb567c06cfdb685b0fe55b16e5bf3` |
| `PANEL_STATE.log` | `87926c7f58273f8a4e464d9b6f1696b157451270f55afba57a98935bcd522ce2` |
| `PANEL_STATE.xml` | `579d3950a5a92b2b6137d527885e31750da5e0b6e26557aa5692128cf6d29ec9` |
| `X11.log` | `1904e5808a7b78505d42c385d1881881ea19e1e342a8919ed5c94268ca492b0f` |
| `X11.xml` | `da92b253d73011088240951108945903ad002221084418bbdefaef8d3cbd32b4` |
| `contract-check.log` | `d18b1fa218932070dab553d48b520af363f6dbb1d80c6abb15fbedebb87493c4` |
| `delta-r6.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `manifest-delta.log` | `8bcde5af02ef2cfaebc7ee4891c2383bf58ac79751b36b60dfff55c4d06c5707` |
| `r5-modules-after.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `r5-modules-before.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `r6-repeat.sha256` | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `r6.sha256` | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `repack-candidate.log` | `0a01ac3807c3f4cf28ec81f2a111a06c2276b278a44f7dc362a87b6d66d795b0` |
| `repack-repeat.log` | `13f1568af8b72d5805f9e061b7a3eda0b3637c14869e385b1184e537b7f60b00` |
| `steps.log` | `66c8e2f0e5910ab09870a2edfacd99f83d14953d7ae3807a3bf9a66c1e024ac0` |
| `updated-modules-after.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `updated-modules-before.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `updated-stage.log` | `d36b149fb16ff37797f23f100a65ea84ac2b7e755e17a1f6a4dca0de044005f3` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `beb772303b6fd05dd127f3a0943b564e2b1ea98513775974b4be82f90acac118` / `63976483303195755d44ef331db8f7b3f5677182d34a0636779cec1a2bd12c10` |
| `A.log` / `B.log` / `vm-serial.log` | `a33325dc9096c7bd9b62f6a72f720243304cc3a2b338c3e55126aa86e81b3c19` / `de8f68f9f2706e17d787fbdebf4749737091dda4dbb9e4e0438d85a7f12d60c8` / `45def7133a8060c543357415971bb69e3ef55db57ded93baea98421bb1ae616d` |
| `vm-serial-run1.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `2bfb59c3ff15f99b3dfe8340bc487f659bd7e29378f41f26966fba272fac9023` / `4d5d07a5622da5016fd089f49331e137643fd94b031419b496af6caeda7a99d5` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `7d1ec4a279c584fa9b0802f588ffb1fa2c4ec49cd9200cae9d5664fb3bd80e46` |
| R6 archive / sidecar (оба прогона) | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` / `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| R6 archive bytes / repeat bytes | 2 233 108 / 2 233 108 |
| `release_subscription_prefix.py` кандидат / родитель | `5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62` / `4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45` |
| `src/xgw/watch/panel.py` R6 / R5 | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` / `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` |
| `release_repack.py` / `build_release.py` / baseline | `84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508` / `0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26` / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Прежний отчёт MD / JSON | `34a0e2cb4ea1964ba6a5f7728786ffa9f539e4bccf14c8b5ba4a84f50497863e` / `92c5012b4a44d770117dd69c368d609c87369a54d2ea9419efa15983975cd3cb` |
| Локально сохранённые R6 архивы | `artifacts/r6-candidate/` и `artifacts/r6-repeat/` (архив + sidecar каждый) |
