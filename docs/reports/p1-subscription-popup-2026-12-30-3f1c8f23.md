# ThinkCentre · P1 · Повторный выбор второй подписки в списке Qt (итог: BLOCKED — X11-наведение мыши)

**Итог: BLOCKED.** Исправление сценария сработало для offscreen: `BASELINE` — **6 отказов,
все 6 по отсутствию нумерации `1/2`**; `PARENT` **6/6**, `INPUT` **6/6**, `REVERSE` **6/6**,
`REPEAT` **6/6**, `DASHBOARD` **112/112**, `TARGET` 8/8, `LISTING` 13/13, `BUILTIN` 3/3,
`ACCESS` 2/2, `SIDEBAR` 44/44, `WINDOW` 9/9, `MAP` 1/1, 184 уникальных идентификатора,
`PRIOR_XML` 106/106, 0 POST. Однако в **X11 (`xcb`)** новый помощник
`_click_second_subscription` падает на проверке `assert view.currentIndex() == target`
(строка 344) после наведения: в `X11` — **3 failed, 21 passed** (все три `*-mouse`), в
`X11_REVERSE` — **3 failed, 3 passed** во втором прогоне (в первом — 1 failed
`live-mouse`). Вне VM на хосте тот же кандидат под `xvfb-run`/`xcb` проходит 6/6 трижды;
в VM `xcb` наведение не переводит `currentIndex` на вторую строку до клика, тогда как в offscreen всё проходит. `contract-check` остановился после `ACCESS 2 PASS` на `X11`;
`C_RC=1`. Поставка R4 не менялась, рабочее дерево R2 не затрагивалось;
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-popup-2026-12-30-3f1c8f23` |
| task_sha / task_sha256 | `1ab4e5da3c42c9810f2e89fdd7a01e612b51640b` / `fd6759d25ac86e39eccb489c054eac4cff9d3a42f70bc705476e1039d88e8d21` |
| candidate / parent | `3f1c8f23009a95062307f16fa3f922c6378cdfa5` / `726aacf22873ac3bb37dec2e710a86e194de6268` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-popup-20261230` / `79c40f990d826b3185cda65acf7554e92f1b11d4d769b24070324ae8994b10a5` |
| candidate_tar / parent_tar | `a1267e7a1c9fba09a7655ade1e71fde26f891e7747b4a3e42b5a1084f4ba976b` / `d17980bf101f7379c6a61bdc1c80caa29f5f3d844dfe78d2996013776525708c` |
| files / control.tar / dashboard.py | `8961e68805f4e3085499c20a4f4ee4a85dc796bac369bd9b2ea9bd043f5439e0` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` / `64d62f4339acdb03452de22be31ee79b71e6fdabd7ac37b50f28398e748fadfc` |
| gui / delta / names | `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` / `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `d13efbf4db55995e9434e15f312333bb6a00df1d` / `be7422335c5f1da3cd07d3c61e590196e29105e5af3f52ef80a6d71c1dbc7f5b` / `79fb6ed40f3cb89ea8b96464fe97e46fdea4b37bbf2bfc331c4576168d831a90` |
| prior DASHBOARD.xml | `464254bf2d3f46ee1db65aca7822a3f0b6c011fd9db838c1a12ce7e54ceb5e72` (106/106, доступен) |
| Время | `started_at_utc=2026-12-30T07:12:30Z`, прогон 1 `07:15:36–07:23:55Z`, прогон 2 `07:31:00–07:38:52Z`, `finished_at_utc=2026-12-30T07:41:09Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `3f1c8f23…`; изменён
  только `tests/test_vpn_ui_dashboard.py`; поставляемое дерево R4 не менялось (`delta` — 7
  файлов R2→R4, `names` — 39, сверка с `bd7db509…` и `71c85e43…` — без отличий); бандл,
  архивы, прежние отчёты (`d13efbf4…`, `df7906be…`, `a82f3573…`) сверены. Пин `gui`
  в этой карточке — `42f64410…` (три строки), совпал; пин `dashboard.py` — `64d62f43…`.
- **INPUTS=PASS:** 8 входов — `candidate.tar` `a1267e7a…`, `parent.tar` `d17980bf…`,
  `control.tar` `fc95fc4d…`, `dashboard.py` `64d62f43…`, `gui` `42f64410…`, `delta`
  `eee1e64b…`, `names` `5c363e68…`, `prior.xml` `464254bf…`; `sources.sha256` `1f85ff5a…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none`, вход только для чтения, отдельный носитель результатов, без общих
  каталогов; `qemu-img check` без ошибок; исходный образ не изменён.
- **PACKAGES=PASS:** `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` (совпадает с
  принятой проверкой picker/input; расхождений нет); Python 3.12.3, pytest 8.4.2,
  PyQt6 6.6.1.

## Результаты прогона 2 (основной, последний)

| Фаза | Ожидалось | Факт | Итог |
| --- | --- | --- | --- |
| BASELINE (control R2 + новый тест) | 6 отказов по нумерации | **6 failed** (25,39 с); все 6 — `initial.startswith("1/2 · primary")` ложно на `primary  ·  отвечают 15` (строка 402) | PASS |
| PARENT | 6/6 | **6 passed** (20,42 с) | PASS |
| INPUT | 6/6 | **6 passed** (16,26 с) | PASS |
| REVERSE | 6/6 | **6 passed** (17,76 с) | PASS |
| REPEAT | 6/6 | **6 passed** (16,95 с) | PASS |
| X11_REVERSE | 6/6 | **3 failed, 3 passed** (20,56 с); `unmeasured-mouse`, `stale-mouse`, `live-mouse` | **FAIL** |
| TARGET | 8/8 | 8 passed (9,59 с) | PASS |
| LISTING | 13/13 | 13 passed (3,47 с) | PASS |
| BUILTIN | 3/3 | 3 passed (5,56 с) | PASS |
| ACCESS | 2/2 | 2 passed (2,83 с) | PASS |
| DASHBOARD | 112/112 | **112 passed** (164,63 с) | PASS |
| SIDEBAR | 44/44 | 44 passed (8,86 с) | PASS |
| WINDOW | 9/9 | 9 passed (23,87 с) | PASS |
| MAP | 1/1 | 1 passed (3,47 с) | PASS |
| X11 | 24/24 | **3 failed, 21 passed** (51,17 с); все три `*-mouse` | **FAIL** |
| contract-check | PASS | **FAIL**: `TARGET 8 PASS`, `DASHBOARD 112 PASS`, `SIDEBAR 44 PASS`, `WINDOW 9 PASS`, `MAP 1 PASS`, `LISTING 13 PASS`, `BUILTIN 3 PASS`, `ACCESS 2 PASS`, затем останов на `X11` | **FAIL** |

- `steps.log`: `BASELINE RC=1`, `PARENT RC=0`, `INPUT RC=0`, `REVERSE RC=0`, `REPEAT RC=0`,
  `X11_REVERSE RC=1`, `TARGET RC=0`, `LISTING RC=0`, `BUILTIN RC=0`, `ACCESS RC=0`,
  `DASHBOARD RC=0`, `SIDEBAR RC=0`, `WINDOW RC=0`, `MAP RC=0`, `X11 RC=1`; `C_RC=1`.
- **Первое расхождение X11/X11_REVERSE:** `tests/test_vpn_ui_dashboard.py:344` в
  `_click_second_subscription` — `assert view.currentIndex() == target`: после наведения
  (`hover(0, sub:primary)`, `hover(1, sub:backup)`) `view.currentIndex()` не равен целевому
  индексу; до клика по строке не доходит. В прогоне 1: `X11` — 3 failed/21 passed,
  `X11_REVERSE` — 1 failed/5 passed (`live-mouse`), остальные фазы также `RC=0`.
- **BASELINE:** 6/6 падений — только по нумерации (`1/2`); контрольные ошибки R2 не
  устанавливают причину симптома на рабочем экране.
- **POST:** 0; фикстуры `dashboard` не зафиксировали управляющих запросов; реальный опрос
  не инициировался.

## Идентификаторы, порядок, пересечения и прошлый XML

- **184 уникальных идентификатора** = `DASHBOARD 112 + SIDEBAR 44 + WINDOW 9 + MAP 1 +
  LISTING 13 + BUILTIN 3 + ACCESS 2`; наборы попарно не пересекаются; `TARGET 8` и
  `X11 24` — подмножества объединения; пропусков нет.
- **Порядок:** `INPUT` = `live-keyboard, live-mouse, stale-keyboard, stale-mouse,
  unmeasured-keyboard, unmeasured-mouse`; `PARENT`, `REPEAT`, `BASELINE` — тот же порядок;
  `REVERSE` и `X11_REVERSE` — точная обратная последовательность; шесть новых в `DASHBOARD`
  и `X11` идут в прямом порядке.
- **Точные пересечения:** `TARGET ∩ DASHBOARD = 2` (каталог подписок, picker),
  `TARGET ∩ LISTING = 5`, `TARGET ∩ BUILTIN = 1`, `TARGET ∩ X11 = 8`;
  `X11 ∩ DASHBOARD = 16`, `X11 ∩ WINDOW = 2`, `X11 ∩ LISTING = 5`, `X11 ∩ BUILTIN = 1`,
  `X11 − TARGET = 16`; `PARENT = INPUT = REVERSE = REPEAT = BASELINE = X11_REVERSE` по
  ключам = 6 новых сценариев; `PRIOR_XML ∩ DASHBOARD = 106`, `PRIOR_XML ∩ new = 0`,
  `PRIOR_XML = DASHBOARD 112 − 6 новых`.
- **PRIOR_XML=AVAILABLE/PASS 106/106:** `DASHBOARD.xml` предыдущей проверки (`464254bf…`)
  доступен; все 106 прежних идентификаторов совпали и имеют `passed`. Локально сохранены
  `DASHBOARD.xml` и `WINDOW.xml` обоих прогонов; в отчёт не публикуются.

## Диагностика X11

- Исправление сценария (активация окна, `setFocus`, ожидание экспонирования попапа,
  наведение на первую строку, затем на вторую, закрытие попапа в `finally`) устранило
  прежний offscreen-сбой: в offscreen все шесть выборов проходят в `PARENT`, `INPUT`,
  `REVERSE`, `REPEAT` и в панели; контроль R2 даёт ровно шесть отказов по нумерации.
- В `xcb` внутри VM наведение не переводит `view.currentIndex()` на вторую строку до
  клика, поэтому проверка `assert view.currentIndex() == target` падает; в первом прогоне
  это затронуло 3 мышиных случая в `X11` и 1 в `X11_REVERSE`, во втором — 3 и 3. Вне VM на
  хосте тот же кандидат под `xvfb-run`/`xcb` трижды прошёл 6/6 (диагностика, не зачёт).
  Это указывает на особенность доставки/обработки наведения в X11-сеансе VM, а не на
  изменение поставляемого кода: поставка R4 и R2 не менялась, offscreen и прежние
  X11-проверки проходят, 0 POST.
- Требования карточки «X11 24/24 и X11_REVERSE 6/6» не выполнены, `contract-check` не
  завершён; приёмка заблокирована до исправления X11-наведения/ожидания в сценарии.
  Установка R4 по-прежнему требует отдельного решения владельца.

## VM и SHUTDOWN

- Оба прогона: автономная Ubuntu 24.04 amd64, принятый образ `56c6af44…`, KVM, 4 vCPU,
  4096 МБ, `-nic none`, вход только для чтения, отдельный носитель результатов; новые
  instance-id; `QEMU_RC=0`; гость штатно выключен; `qemu-img check` без ошибок; принятый
  образ не изменён; `SHUTDOWN=PASS` (`guest_power_down=true`, `image_check_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`).

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`BASELINE=PASS` (6/6 по нумерации), `PARENT=PASS` 6/6, `INPUT=PASS` 6/6,
`REVERSE=PASS` 6/6, `REPEAT=PASS` 6/6, `TARGET=PASS` 8/8, `LISTING=PASS` 13/13,
`BUILTIN=PASS` 3/3, `ACCESS=PASS` 2/2, `DASHBOARD=PASS` 112/112, `SIDEBAR=PASS` 44/44,
`WINDOW=PASS` 9/9, `MAP=PASS` 1/1, `PRIOR_XML=PASS` 106/106, **`X11_REVERSE=FAIL`**
(3/6 во втором прогоне; 5/6 в первом), **`X11=FAIL`** (21/24 в обоих), **`SHUTDOWN=PASS`**,
**`OVERALL=BLOCKED`**. Причина — падение `assert view.currentIndex() == target` при
наведении в X11-сеансе VM; offscreen и прежние проверки прошли, поставка не изменена,
0 POST. `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

## Свидетельства и SHA-256 (полные, прогон 2)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `1f85ff5ae4d74c02515ecc6b78e1744255031c6b28f9236c4389466021bdd810` |
| `BASELINE.xml` / `PARENT.xml` / `INPUT.xml` | `3db67613529fe4f976c84b31d3323f0ab85205303b71efd2814c2dc36fe9ab70` / `b8cf53bcade76e8f9140003fb4d4197ddb0e37ee5e34afa292b2f5ab37c17a5b` / `6bc042acd6a06e76acf9a483fdb9cf2c7aea601a3093c87425a1dbb7355051a6` |
| `REVERSE.xml` / `REPEAT.xml` | `c3e91b8ebb92d11eb55314642e9a899231a66f00df09a1b61ece29cfc2c651fd` / `2e0cbd2bf7981151de0cff33a5b2523729e0dd416ee1e608ac8758e0434e45c9` |
| `X11_REVERSE.xml` / `X11.xml` | `dec8103bffc4a4aebe21ca106524a194b0ab4ff0776bf566d8896beb4b9fe477` / `ffcf62c6925dc08ecebfc8bf32500d703a80b87a07e70e410fd3a7d398bc7bab` |
| `DASHBOARD.xml` / `WINDOW.xml` | `5cccf3b7266f8bc3cffb15f453ea0b16ed8338ff5f4dc14e253ee08c4d4b7a71` / `48cbeb76967b39ab83c7752fd6a635ce08c3b65e873f37819efe02deafa3ed45` |
| `steps.log` / `contract-check.log` / `C.log` | `8ea53d52342d7acfb6ef566547d8aeac1a0452642048fadfde5ad3264a2ccd68` / `a698351ac0fa34b2a1ecf9999cd83a551f35827e2d4524ca68eebcf625dca473` / `492495aa5ca3cfdd93863206817241e9e95cd574c9ba6f25f3e28f5fd07d3928` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` (прогон 2) | `44e5958297774fa3594f8062f1246ca93e6dbf821c1869faeaebaec78d927270` / `733943d7b9b72ba9e9bc48efde16eef3894fba53c1da3a54054cbcb77fe7a518` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `a0cfa91922e71de19f375210266be07d351a17d9a81540274dcc974873c5b2a1` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
