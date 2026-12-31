# ThinkCentre · P2 · Скрытая подписка при запаздывающем обновлении каталога (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM на исходном R5 **CONTROL: 7 отказов, 1 успех**
(56,08 с, RC=1): при скрытии backup-подписки её строки из старого `inventory.json`/запаса ядра
попадают в `servers` и в picker (`live-complete`, `live-partial`, `withdrawn-partial`), а в
мобильной группе остаётся ссылка на скрытый источник (`mobile-*`, `shared-*`); проходит
только `withdrawn-complete`. На временной установке с **единственной заменой
`src/xgw/watch/panel.py`** (`DELTA_R5=PASS FILES=636 CHANGED=1 PATH=watch/panel.py`):
**HIDDEN=PASS CONTROL=7/1 FIXED=8 X11=8** — все 8 случаев проходят в PANEL_STATE и X11, строк
и ссылок на скрытую подписку нет, после восстановления обе подписки снова доступны.
**PANEL_STATE 38/38**, **DASHBOARD 136/136**, **X11 68/68**,
**`CONTRACT=PASS DASHBOARD=136 PANEL_STATE=38 X11=68 UNIQUE=174`**; прежние ключи
**PRIOR_DASHBOARD 136/136**, **PRIOR_X11 60/60**, **PRIOR_PANEL_STATE 30/30**;
`PANEL_SWITCH=PASS CASES=18 PER_BACKEND=18`, `PRESS=PASS MOUSE=6 KEYBOARD=6 X11=12`,
`POPUP=PASS MOUSE=4 KEYBOARD=4 X11=8`, `RETRY=PASS ... CHOICES=8 CANCELLED=6 REPEATED=6`.
`DELTA_R4` 766/1; `PREFIX=PASS` для `r5`/`updated` (636 файлов, 9 модулей, различие только
`watch/panel.py`); `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз не
затронут; 0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-hidden-inventory-2026-12-31-392c53c7` |
| task_sha / task_sha256 | `7e6ec0e80e0508761290db668b50129c74408678` / `2a4f7374acf46a064dbd946346d53e3916ee4a5e54d509ae4ac05f2a46d06354` |
| candidate / candidate_sha | `392c53c7b7a6f36992337d1a9aff0b190c01f23a` / `392c53c7b7a6f36992337d1a9aff0b190c01f23a` |
| parent | `64192ac2ea8c403872dfead09a3b854fb23ca4f9` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-hidden-inventory-20261231` / `f3bd158503037f16f7afe3c6631e34577ced0c3c0e3b4e359f81cb00804737c4` |
| candidate_tar / parent_tar / files | `e0a97f77…` / `a4e7a90e…` / `705e0be5…` |
| dashboard / panel_py (test) / pipeline | `fbdf8067…` / `f9162652…` / `4d493d43…` (parent `b8bc31b9…`) |
| driver / parent_driver / exporter | `4af408fc…` / `abe6c420…` / `644126c0…` |
| delta / delta4 / delta5 / names | `f1fcd3e3…` / `a7019aef…` / `5d86c257…` / `5c363e68…` |
| watch/panel.py родитель / кандидат | `957bbe00…` / `2c77c5a6…` |
| prior report (MD/JSON) | `98bc64d030f0b3de2bd46995b71623a236a473ee` / `7b0daa98…` / `92591b43…` |
| prior Qt report (MD/JSON) | `71aed928d0405fd816f6ff19c0916f2026f22dd8` / `bdf8085d…` / `073595b9…` |
| prior XML DASHBOARD / X11 / PANEL_STATE | `e7ca80d5…` / `508a87d2…` / `0e715672…` |
| ancestry.txt SHA-256 | `63f6fd58bbe8cbe030cd796416fbe0c40f6dfdb17e86675129b3eed13ce11e8c` |
| Время | `started_at_utc=2026-12-31T13:32:30Z`, VM `13:01:42–13:22:33Z` (1252 с), гость `13:03:39–13:22:18Z`, `finished_at_utc=2026-12-31T13:25:02Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `392c53c7…`; от цели `0←134`, от R2-основы — `0←74`; бандл `f3bd1585…` проверен, один
  head, родитель подтверждён. Изменены три файла: `src/xgw/watch/panel.py`
  (`957bbe00…` → `2c77c5a6…`; при формировании списка пропускаются строки источника из
  `cfg.managed.hidden`), `tests/test_subscription_pipeline.py` (`b8bc31b9…` → `4d493d43…`;
  добавлен `test_hidden_subscription_stays_out_of_old_inventory` на 8 случаев),
  `docs/helpers/release_subscription_prefix.py` (`abe6c420…` → `4af408fc…`; добавлен
  `prepare_source` для отдельного префикса с исправленным `panel.py`).
  `test_vpn_ui_dashboard.py`, `test_panel.py` и поставка R5 не менялись.
- **ANCESTRY=PASS:** `packed 580d2c91… 132 72`; `mobile 64192ac2… 133 73`;
  `hidden 392c53c7… 134 74` (SHA-256 `63f6fd58…`).
- **INPUTS=PASS:** `sources.sha256` — **13 строк**, всего файлов с ним **14**; SHA-256
  `924f6cb6145ef046f2b06ae0db3a423f67dbf96d94a60a8c40847875b80941ab`. Входы:
  `candidate.tar` `e0a97f77…`, `parent.tar` `a4e7a90e…`, `candidate.tar.gz` `d2024c2c…`,
  `candidate.sha256` `6cb70bbf…`, `reference.tar.gz` `d26f2038…`, `reference.sha256`
  `cc11330e…1599`, `delta`, `delta4`, `delta5`, `names`, `prior-DASHBOARD.xml` `e7ca80d5…`,
  `prior-X11.xml` `508a87d2…`, `prior-PANEL_STATE.xml` `0e715672…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (исходный R5, 8 hidden) | **7 failed, 1 passed** (56,08 с); успех — `withdrawn-complete` | 1 |
| PANEL_STATE (обновлённый префикс) | **38 passed** (237,95 с): 30 прежних + 8 hidden | 0 |
| DASHBOARD | **136 passed** (314,15 с) | 0 |
| X11 | **68 passed** (340,97 с): 60 прежних + 8 hidden | 0 |

- `steps.log`: `CONTROL RC=1`, `PANEL_STATE RC=0`, `DASHBOARD RC=0`, `X11 RC=0`;
  `IMPORTS=PREFIX` во всех фазах; `CONTROL` = ровно 8 hidden-ключей; в PANEL_STATE/X11 нет
  `_click_second_subscription`.
- **DELTA_R5=PASS:** `FILES=636 CHANGED=1 PATH=watch/panel.py`; в `r5` и `updated`
  сверены 636 файлов; `r5`-модули `d93e21dd…`, `updated` — `8defa884…`, различается только
  `watch/panel.py` (`957bbe00…` → `2c77c5a6…`); `PREFIX=PASS`, `MANIFEST=MATCH FILES=636`.
- **PRIOR:** DASHBOARD 136/136; X11 60/60 = текущие 68 − 8 hidden; PANEL_STATE 30/30 =
  текущие 38 − 8 hidden; popup-свойства совпали с прежними XML; 18 пар `panel_switch`
  совпали с прошлым отчётом. `CONTRACT` подтвердил 8 пар hidden между PANEL_STATE и X11
  и 174 уникальных случая.

## HIDDEN: 4 вида × полный/неполный каталог (8 случаев)

| Вид / полнота | CONTROL (исходный R5) | PANEL_STATE и X11 (исправлено) |
| --- | --- | --- |
| Вид / полнота | CONTROL (исходный R5) | PANEL_STATE и X11 (исправлено) |
| --- | --- | --- |
| `live-complete` | FAIL: backup-строка в servers и picker (backup_rows=1, in_picker=true, selected=true) | PASS: строк и ссылок нет; restored_visible=1 |
| `live-partial` | FAIL: backup-строка в servers и picker (1/true/true) | PASS: строк и ссылок нет; restored_visible=1 |
| `withdrawn-complete` | PASS: строки нет (0/false/false); restored_visible=0 | PASS: строк и ссылок нет; restored_visible=0 |
| `withdrawn-partial` | FAIL: backup-строка в servers и picker (1/true/true) | PASS: строк и ссылок нет; restored_visible=1 |
| `mobile-complete` | FAIL: backup-строки нет, но mobile_refs=1 (скрытый backup в источниках мобильной группы) | PASS: mobile_refs=0; hidden_mobile=0, restored_mobile=1 |
| `mobile-partial` | FAIL: то же — mobile_refs=1 | PASS: mobile_refs=0; hidden_mobile=0, restored_mobile=1 |
| `shared-complete` | FAIL: mobile_refs=1, sources=[main, backup] вместо [main]; алиас main не снимает блокировку | PASS: mobile_refs=0; hidden_mobile=1, restored_mobile=1 |
| `shared-partial` | FAIL: то же — [main, backup] вместо [main] | PASS: mobile_refs=0; hidden_mobile=1, restored_mobile=1 |

- **Исходный R5 (утечка):** `withdrawn-inventory` в полном каталоге уже не содержит строки
  backup, и старый запасной ядра не подмешивается — случай проходит. В `live-*` строка
  backup из старого запаса ядра/инвентаря попадает в `servers` (1 строка) и в picker
  (`in_picker=true`, `selected=true`), даже после скрытия. В `withdrawn-partial` старый
  запасной возвращается в неполный каталог — та же утечка. В `mobile-*` и `shared-*` строки
  backup в `servers`/picker нет, но `mobile_refs=1`: скрытый backup остаётся в `sources`
  мобильной группы; при `shared` общий отпечаток даёт `['main','backup']` вместо `['main']`,
  и обычное имя `main` не снимает блокировку.
- **Исправленный `watch/panel.py`:** во всех 8 случаях `backup_rows=0`, `mobile_refs=0`,
  `in_picker=false`, `selected=false`; `hidden_sources=1`, `restored_sources=2`;
  `hidden_mobile=1` только у `shared`, `restored_mobile=1` у `mobile`/`shared`;
  после восстановления `live-*` и `withdrawn-partial` показывают запасной сервер
  (`restored_visible=1`), `withdrawn-complete`, `mobile-*`, `shared-*` — 0 строк; обе
  подписки снова видны (`2/2 · backup`), при возврате выбирается `sub:main`.
- **Когда строка была видна в Qt:** на исходном R5 — только `live-complete/partial` и
  `withdrawn-partial`; в `mobile-*`/`shared-*` строки не было, оставалась лишь ссылка в
  мобильной группе; `withdrawn-complete` не показывал строку. На исправленном варианте
  строк и ссылок нет ни в одном случае, после возврата подписка восстанавливается.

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

- В каждом режиме 8 `popup_choice`, 6 отмен, 6 успешных `popup_retry`; `details` — без
  повтора; 12 сценариев кнопки и 18 пар `panel_switch` совпали с прежними отчётами; 0 POST.
- **Локальная поправка:** при извлечении C в гостевой скрипт попали два абзаца прозы после
  блока кода, из-за чего после успешных прогонов всех четырёх фаз возникла ошибка
  `line 161: В: command not found` (RC=127) до запуска D и выходной каталог остался пуст.
  Проза удалена, тесты/панель/пины не менялись; полный повтор дал `C_RC=0`, 19 выходов и
  заполненный `contract-check.log`. Первый прогон сохранён (`vm-serial-run1.log`).
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1252`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5HID_INNER_RC=0`,
  `R5HID_END_UTC=13:22:18Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы и неизвестное по R2:** только офлайн-VM и синтетические каталоги стенда R5;
  рабочий шлюз остаётся на R2 с одной подпиской, реальный сценарий скрытой подписки на нём
  не проверялся и выводы на R2 не распространяются. `DIRECTORY=NOT_RECHECKED`,
  `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
  `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
  `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
  `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (132/72, 133/73, 134/74),
`INPUTS=PASS` (13 строк, 14 файлов), `ENVIRONMENT=PASS`, `DELTA_R4=PASS`, `DELTA_R5=PASS`
(636 файлов, изменён только `watch/panel.py`), `PREFIX=PASS`, `CONTROL=PASS` (7/1,
успех `withdrawn-complete`), `PANEL_STATE=PASS` 38/38, `DASHBOARD=PASS` 136/136,
`X11=PASS` 68/68, `HIDDEN=PASS` (7/1 → 8/8 в обоих backend), `PRESS=PASS` (6+6),
`POPUP=PASS` (4+4), `RETRY=PASS` (6+6), `PANEL_SWITCH=PASS` (18 на backend),
`PRIOR_DASHBOARD=PASS` 136/136, `PRIOR_X11=PASS` 60/60, `PRIOR_PANEL_STATE=PASS` 30/30,
`CONTRACT=PASS` (`UNIQUE=174`), `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Исправление в
`watch/panel.py` (пропуск строк источника из `cfg.managed.hidden` при сборке списка) снимает
утечку скрытой подписки как из обычных строк/пикера, так и из ссылок мобильной группы, и
восстанавливает обе подписки после возврата. Установка R5 на рабочий шлюз требует
отдельного решения владельца, новой строгой проверки и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `e0a97f77a9b628d2d9553bac3fd920e128fe9d834253d7ffd1f1a61256563e5b` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `delta5` | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `a4e7a90e1a28dd232050af8abc17876b3c088c23badd3894430587670cba1adc` |
| `prior-DASHBOARD.xml` | `e7ca80d52e90e4ece06cfe22bd69d1b6ea83597caf91af9968e7a1b7d559a310` |
| `prior-PANEL_STATE.xml` | `0e715672675aef5507abbdf464581995f54241cd1b60d170972bb38e5b098e3a` |
| `prior-X11.xml` | `508a87d2b91dbdc37321b0df3d3cfedc91af55b63ba510d1e6a169755cba3ec9` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 19 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `f40b59674e8d3b1223153d9e27a570b0817bdf4384f23de6cb7993e7664611b4` |
| `CONTROL.xml` | `a097c47d2cf4214904db264b56a1728b8aa859704b5331fd2da5e4ea10d03549` |
| `DASHBOARD.log` | `7942379f6ef490fd72563330cb17905fd5644dd5fbb026510c36af57efa702d2` |
| `DASHBOARD.xml` | `a8b9a22b87976664fd38b5d17e8e307365c028a27e6499a7b38a4d44027a689a` |
| `PANEL_STATE.log` | `7747249fe55a70d77605d5c82afc5b89def3f1d640c26d1bc97dfdacce44f93a` |
| `PANEL_STATE.xml` | `6d2536f847db240edc72738cf6a778389681d2b11d6ce693236e515d7fb5726f` |
| `X11.log` | `b2a9e082eead1e5e9d74029a097c52c0e90f47a7ff1970e10d68e7c887e38f89` |
| `X11.xml` | `2bba05542bd91853f47ed3ad3dac8e6b2253d89392a0d7c9431a44e54ba49b8e` |
| `contract-check.log` | `7e52a0ec08a480c989a5e2801a8d682a5d9676ddb2578af727098746c7faa844` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `manifest-delta.log` | `8bcde5af02ef2cfaebc7ee4891c2383bf58ac79751b36b60dfff55c4d06c5707` |
| `r5-modules-after.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `r5-modules-before.sha256` | `d93e21dd9fb027aec68b7f45c436a92b08544842be505ef8576b34a702b99534` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `steps.log` | `66c8e2f0e5910ab09870a2edfacd99f83d14953d7ae3807a3bf9a66c1e024ac0` |
| `updated-modules-after.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `updated-modules-before.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `updated-stage.log` | `e749f941893b6f1a6139dc0b2e84946efd9aba3c08286752e26bedac5beb99e1` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `924f6cb6145ef046f2b06ae0db3a423f67dbf96d94a60a8c40847875b80941ab` / `63f6fd58bbe8cbe030cd796416fbe0c40f6dfdb17e86675129b3eed13ce11e8c` |
| `A.log` / `B.log` / `vm-serial.log` | `5d7be1fb0a1fc94b73333f489e79cc681918449c245ad0f72e1d27bddf54b519` / `2a4987e44af3933fa6c399d89b0ce0eb97e617eb300dada553dee9906f2f5896` / `56b869d0194bc991f68eea37170237f229c99ba1eb794ea08bf35cba066eedd2` |
| `vm-serial-run1.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `6671734f048147d62058474f0eea621fac71aaac4ea5bad692d102cb876f1c4a` / `bd086531f6ed11f3ffcfb156a4a923c2f7dd4d45a616f438889b6bacb505c8e4` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `6c87f01012ca91ce4046c703a2a635dfd0047c31992d0daacd1b3dd83dccd0ce` |
| `src/xgw/watch/panel.py` кандидат / родитель | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` / `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` |
| `test_subscription_pipeline.py` кандидат / родитель | `4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965` / `b8bc31b91d9d0488642f210454cdc791d0a0cd6f3e2db11f7a06c13a83826a13` |
| `release_subscription_prefix.py` кандидат / родитель | `4af408fcff37cb11623366163fde9d923eac1009526ceaeb1e1ce02bb544ed45` / `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` |
| `test_vpn_ui_dashboard.py` / `test_panel.py` | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` / `f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний отчёт MD / JSON | `7b0daa98d300230dcd8cbcb274a4080ff53baaa77da801e7c5cf82f01f74f54f` / `92591b4312ea96b3a9d8e3515f8c3ffde3df37e8429c834dfe4ae8fc2d3274ee` |
