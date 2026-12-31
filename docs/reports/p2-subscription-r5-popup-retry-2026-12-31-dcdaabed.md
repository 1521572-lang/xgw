# ThinkCentre · P2 · Повторный выбор подписки после обновления открытого списка Qt (итог: BLOCKED)

**Итог: BLOCKED.** В одноразовой офлайн-VM **DASHBOARD 136/136** (325,80 с) прошёл, включая
**8 записей `popup_choice`** и **6 `popup_retry`** (все шесть повторов успешны, JUnit из VM);
**CONTROL** на R4 — 12 ожидаемых отказов (43,45 с). Но **PANEL_STATE** и **X11** остановились
на сборе: `tests/test_subscription_pipeline.py:8` импортирует
`_click_second_subscription` из `test_vpn_ui_dashboard`, а кандидат переименовал помощник в
`_click_subscription` (вызов остался и в строке 88). Итог: PANEL_STATE — **1 error, 0
выполнено** (RC=2); X11 — **30 собрано / 1 error, 0 выполнено** (RC=2). `CONTRACT`
остановился на `read()` (`ValueError: junit_identity`) из-за error-XML; `steps.log`
`PANEL_STATE RC=2`, `X11 RC=2`. Поэтому 42 случая X11, 12 PANEL_STATE, 148 уникальных, X11
press/popup/retry и сравнение ключей X11/PANEL_STATE не подтверждены. 18 выходов и
`SHA256SUMS` сохранены; `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз
не затронут, 0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p2-subscription-r5-popup-retry-2026-12-31-dcdaabed` |
| task_sha / task_sha256 | `6c0be8684cbb74b25d4e635b8b6e0959503376a8` / `4d3ecba1d4326826f710b1ee05e1da68955414e6cbdd4482a326105f8846cf73` |
| candidate / candidate_sha | `dcdaabedfb40fcbdb655c62d82115b24345db772` / `dcdaabedfb40fcbdb655c62d82115b24345db772` |
| parent | `195e57042d0b0854621b6ef70abe3a60ce831642` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-popup-retry-20261231` / `3cd6606dd2058954e8dc29abcef777a1638f6ee71fc2bc80a8d908fcc3278133` |
| candidate_tar / parent_tar / files | `9b76dfea…` / `51d87430…` / `8961e688…` |
| dashboard / parent_dashboard | `fbdf8067…` / `e9c057a8…` |
| pipeline / driver / exporter | `5b49c59c…` / `abe6c420…` / `644126c0…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior report (MD/JSON) | `036f9cd496d48dbbd1b8eb9b600fe91b08763cb2` / `0b67864f…` / `27c28f30…` |
| prior Qt XML DASHBOARD / X11 / PANEL_STATE | `59c0da84…` / `918649b9…` / `8dce8121…` |
| current XML DASHBOARD / X11 / PANEL_STATE | `38cb1934…` / `b150cbfe…` / `3c5872ba…` |
| ancestry.txt SHA-256 | `42626140ae4cf6c4a7534d85bb2273eb7f799ee998598e20cac2ad9ef43f211c` |
| Время | `started_at_utc=2026-12-31T07:22:30Z`, VM `07:23:37–07:34:53Z` (676 с), гость `07:25:38–07:34:42Z`, `finished_at_utc=2026-12-31T07:38:34Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат — `dcdaabed…`;
  от цели `0←130`, от R2-основы — `0←70`; бандл `3cd6606d…` проверен, один head, родитель
  подтверждён. Изменён только `tests/test_vpn_ui_dashboard.py` (`e9c057a8…` → `fbdf8067…`):
  добавлены `record_property("popup_choice")`/`record_property("popup_retry")`, помощник
  `_click_second_subscription` переименован и обобщён в `_click_subscription`; поставка R5 не
  менялась (`delta` 7, `delta4` 1, `names` 39).
- **ANCESTRY=PASS:** `fix 68d80862… 128 68`; `popup 195e5704… 129 69`;
  `retry dcdaabed… 130 70` (SHA-256 `42626140…`).
- **INPUTS=PASS:** `sources.sha256` — **12 строк**, всего файлов с ним **13**; SHA-256
  `b3f4346b8e819b24453afab4eb85b7644d0b94cfe735ba0d7ba2ec0a2527e879`; B подтвердил
  `INPUTS=12 MANIFEST=1 TOTAL=13`. Входы: `candidate.tar` `9b76dfea…`, `parent.tar`
  `51d87430…`, `candidate.tar.gz` `d2024c2c…`, `candidate.sha256` `6cb70bbf…`,
  `reference.tar.gz` `d26f2038…`, `reference.sha256` `cc11330e…1599`, `delta`, `delta4`,
  `names`, `prior-DASHBOARD.xml` `59c0da84…`, `prior-X11.xml` `918649b9…`,
  `prior-PANEL_STATE.xml` `8dce8121…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## Фазы

| Фаза | Результат | RC |
| --- | --- | --- |
| CONTROL (R4) | **12 failed** (43,45 с): `missing second subscription button`; ожидаемо | 1 |
| DASHBOARD | **136 passed** (325,80 с) | 0 |
| PANEL_STATE | **1 error** (9,90 с): `ImportError` при сборе; 0 тестов выполнено | 2 |
| X11 | **1 error** (17,25 с): `ImportError` при сборе; 30 собрано, 0 выполнено | 2 |

- `steps.log`: `CONTROL RC=1`, `PANEL_STATE RC=2`, `DASHBOARD RC=0`, `X11 RC=2`;
  `IMPORTS=PREFIX` присутствует во всех журналах. `PANEL_STATE.xml` и `X11.xml` содержат по
  одной error-записи (без реальных случаев), поэтому `D` упал на `read()` с
  `ValueError: junit_identity` (строка 9) до проверки `steps`; `contract-check.log` (1627 Б)
  содержит traceback.
- **Первое отклонение:** `PANEL_STATE`, offscreen, `tests/test_subscription_pipeline.py:8`:
  `ImportError: cannot import name '_click_second_subscription' from 'test_vpn_ui_dashboard'`.
  Причина: кандидат переименовал помощник в `_click_subscription` только в
  `tests/test_vpn_ui_dashboard.py`; `tests/test_subscription_pipeline.py` остался с импортом
  (строка 8) и вызовом (строка 88). В X11 тот же сбой воспроизведён; X11 включает этот
  pipeline-модуль.

## DASHBOARD: 8 `popup_choice` и 6 `popup_retry` (JUnit из VM)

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

- **`details`** (мышь/клавиатура): `popup_choice.activated=["sub:backup"]`, popup закрыт,
  `source=sub:backup`, поиск очищен, `row=index=1`, `filter=1`; повтора нет.
- **`reorder`**: выбор отменён (`activated=[]`, popup открыт, `source=sub:primary`,
  `search="NL"`, `row=index=1`); затем `popup_retry` выбирает `sub:backup` одним действием
  (`activated=["sub:backup"]`, popup закрыт, поиск очищен, `row=index=0`, `filter=1`).
- **`replacement`**: отмена (`activated=[]`, `source=sub:primary`, `search="NL"`,
  `row=index=0`); `popup_retry` выбирает `sub:new` (`index=1`, поиск очищен, popup закрыт).
- **`hidden`**: отмена (`source=sub:primary`, `search="NL"`, `row=index=0`); состояние
  восстановлено, `popup_retry` выбирает `sub:backup` (`index=1`, поиск очищен).
- Итого в DASHBOARD: **8 выборов**, **6 отмен** (`reorder`, `replacement`, `hidden` × 2
  способа), **6 успешных повторов**; `details` подтверждает выбор без повтора; 0 POST.
  Для X11 записей нет: тесты не выполнялись из-за сбоя сбора.

## Сверка, архивы и SHUTDOWN

- **DASHBOARD:** 136 ключей совпали с прежним `DASHBOARD.xml` (`59c0da84…`), все passed; в
  наборе 12 press-ключей и 8 popup-ключей. **PRIOR_DASHBOARD=PASS 136/136.**
- **X11 / PANEL_STATE:** прежние XML — 42 и 12 ключей; текущие XML содержат по 1
  error-записи и 0 реальных случаев, поэтому сравнение ключей не выполнено
  (`PRIOR_X11`/`PRIOR_PANEL_STATE` — не подтверждены). Значение `UNIQUE=148` из контракта не
  подтверждено: фактически выполнены только 136 случаев DASHBOARD (+12 ожидаемых отказов
  CONTROL).
- **DELTA_R4=PASS** 766/1; **PREFIX=PASS** для `r4`/`r5`, `MANIFEST=MATCH FILES=636`;
  модули до/после совпали: `r4` `56561630…`, `r5` `2a8c3c4d…`; `IMPORTS=PREFIX`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=676`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5RETRY_INNER_RC=1`
  (контракт не прошёл), `R5RETRY_END_UTC=07:34:42Z`; `qemu-img check` без ошибок;
  образ-основа `56c6af44…` не изменён.
- **Локальные поправки/первое отклонение:** локальных поправок нет — A, B, C, D выполнены
  как в карточке; первое отклонение — сбой сбора PANEL_STATE/X11 из-за импорта
  `_click_second_subscription`. Артефакты сохранены штатным D (18 выходов + `SHA256SUMS`
  `ca529203…`).
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб/nspawn/установки
  на шлюзе. Рабочий шлюз остаётся на R2: `DIRECTORY=NOT_RECHECKED`,
  `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`,
  `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
  `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
  `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (128/68, 129/69, 130/70),
`INPUTS=PASS` (12 строк, 13 файлов), `ENVIRONMENT=PASS`, `DELTA_R4=PASS`, `PREFIX=PASS`,
`CONTROL=PASS` (12/12 ожидаемых отказов R4), **`DASHBOARD=PASS` 136/136**,
**`PANEL_STATE=FAIL`** (сбор, 0/12), **`X11=FAIL`** (сбор, 0/42), `PRESS` — только
DASHBOARD 12/12, `POPUP` — только DASHBOARD 8/8, `RETRY` — только DASHBOARD 6/6,
`PRIOR_DASHBOARD=PASS` 136/136, `PRIOR_X11`/`PRIOR_PANEL_STATE` не подтверждены,
**`CONTRACT=FAIL`**, `SHUTDOWN=PASS`, **`OVERALL=BLOCKED`**. Новые проверки повтора в
DASHBOARD подтверждены JUnit из VM: после отмены список снова открывается и выбирает нужную
подписку (backup после перестановки/скрытия, new после замены); `details` подтверждает
выбор без повтора. Для PASS нужно сохранить обратную совместимость
`test_subscription_pipeline.py` (обновить импорт и вызов на `_click_subscription` или
оставить псевдоним), после чего повторить PANEL_STATE/X11 и полный контракт. Установка R5 на
рабочий шлюз требует отдельного решения владельца.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `9b76dfea242455803e59cf8457bb84711b88040901d5c114240bc7c791d291b8` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `51d87430caa82208c717ea7a48b366cb5dea732e9b9aa474719ccbf6dbc98f59` |
| `prior-DASHBOARD.xml` | `59c0da841c37776ede559e5f39444e868f68f42ac2264c95373c637144fde426` |
| `prior-PANEL_STATE.xml` | `8dce81210042daa41b0ef9b2dea20ac0469e4b4c718d223998230b89eb63a24a` |
| `prior-X11.xml` | `918649b9b579464911869ab46af8a181d781d1d20fd15aec8dfe716360211bed` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## 18 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `CONTROL.log` | `a3d4ae0e671b02c8cd10b979bb34d7b04cbd715dedba4a0aed71868a0316a19c` |
| `CONTROL.xml` | `f5c75a48abbcf2ebf534ffb3aa5a43d8b7c5741ab54aa2ea79d6f4b0fc77b41f` |
| `DASHBOARD.log` | `936c887574027db8e01f489d4c7be7601bdad5ac82be5ca16ef1f71c8d86a3f4` |
| `DASHBOARD.xml` | `38cb19349f892a76a2830a3b8d743b76250bd5291d54ae5124543102f949543e` |
| `PANEL_STATE.log` | `e7198cbf7919943c3188548d842fb893db8bd21dcafc4a7daad4cae8ee17b891` |
| `PANEL_STATE.xml` | `3c5872bad65dfa6863802b4a1bce80139c184aef14998fd76b34fc8b824520e1` |
| `X11.log` | `fd0513107c2d35eead8f8f9dc9f11a2ae29f285d864759accdcf6be0a71610a3` |
| `X11.xml` | `b150cbfe37fde49f0fef4c8bdd6cacd8f337ce8f3dc7bb526d9ab9075c2a9c3d` |
| `contract-check.log` | `2d32f6cf04f5f9ae24a2a0250556f9f823fb1fd4347dfe0bf8f4a2459ddb1fb5` |
| `delta.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `r4-modules-after.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-modules-before.sha256` | `56561630b02363f3fdf5a42ac00c8cbc8cca1b0ead03c22026e59a83c2deceac` |
| `r4-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `r5-modules-after.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-modules-before.sha256` | `2a8c3c4d2d7e188d9dbbda98d9bb482608a913b54050d7c44130ca212a85f47d` |
| `r5-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |
| `steps.log` | `6ab463cd88b17f52c5c41b453d347e1ceac5a85c3e82de7fffb1f6aa0a8bbc6b` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `b3f4346b8e819b24453afab4eb85b7644d0b94cfe735ba0d7ba2ec0a2527e879` / `42626140ae4cf6c4a7534d85bb2273eb7f799ee998598e20cac2ad9ef43f211c` |
| `A.log` / `B.log` / `vm-serial.log` | `e023a6d83b891f20d8bcda919ebe094a7429ff5b824deb4612c5b1c71381b077` / `a30a73a664f74c0e6b68c08166550574f178cfcc13d0441449638e7c89ca0e4a` / `ae375fbad7f5f3006b9ca869138c0bb3e15ea8ff7596debc922412749f44cf2d` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `99bdc3e49e294f951741d76e84857a055e7af9c7c678fdae771975771ad8b72f` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `ca529203730a20b769af7821047218a624ed64a02d52635b55773ffaa3128a64` |
| Кандидатский / родительский `test_vpn_ui_dashboard.py` | `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` / `e9c057a857f62c20e7a7d8c07d9fb6e8b43dcedf2a3391f6acece00a6b0c177b` |
| `test_subscription_pipeline.py` (не изменён) | `5b49c59cb5950b7133d43d546c58d52107d757a19e99d573ebd4bd3a6945e21c` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| Прежний отчёт MD / JSON | `0b67864f1b5ec8f23bbe38fbf0726b66ab49dbfd9109b23345fff573864ae970` / `27c28f300ff21dc684a1ea90224c3e7010be7ee75f96c63371b08e6b195f1c0c` |
