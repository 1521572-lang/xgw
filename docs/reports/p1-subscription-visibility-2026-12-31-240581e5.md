# ThinkCentre · P1 · Видимость двух подписок в Qt на R2 и R6 (итог: FAIL)

**Итог: FAIL.** Все четыре фазы завершились с **RC=1**: новые 6 случаев
`test_same_state_subscription_visibility` падают в обоих режимах Qt и на обеих версиях.
Первое отклонение — `R2-OFFSCREEN`, случай `[0-live]`, строка 460:
`assert groups() == dict(zip(names, catalog, strict=True))`. После переключения на «Все»
фактически видны **три** группы — `main`, `backup` и пустая **`manual: 0`**; тест ожидает
ровно две (`main`, `backup`). То же самое на R6 и в X11. В результате R2: **0/6** в каждом
режиме; R6: **44 прежних прошли, 6 новых упали** в каждом режиме. Прежние 44 ключа и
свойства вручную совпали с прежними XML. `visibility`-свойства не записаны (тест
остановился до `record_property`), поэтому поля после «Все» (закрытый переключатель,
popup, выбор второй, поиск) в этом прогоне **не измерены**. Контракт D упал на строке 9
(`steps.log` не равен списку `RC=0`). Сеть не использовалась, POST=0, `SHUTDOWN=PASS`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-visibility-2026-12-31-240581e5` |
| task_sha / task_sha256 | `c5fc20f1ae8c19e14112e9516522891d37f1d0fb` / `7bc37e067eb5ad12fe15f6909b3cdea024a221b62fb0c9f2154eefc74f7f2ed0` |
| candidate / candidate_sha | `240581e5d97cb537fb58252047ce863539d0061a` / `240581e5d97cb537fb58252047ce863539d0061a` |
| parent | `bbdcb44eb1d9b9739c7afba3952cd729aea89d83` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-visibility-20261231` / `960feadd7bdd80549f0d13abb222aeff7ec3781f08a2f65287dd4805f7cfc35e` |
| candidate_tar / parent_tar / files | `2bef265f…` / `a312ad9b…` / `c52e6480…` |
| pipeline / parent_pipeline / prefix | `f435f001…` / `60ef2732…` / `a82e82d6…` |
| delta / delta5 / names | `f1fcd3e3…` / `5d86c257…` / `5c363e68…` |
| R2 / R6 / sidecar R6 | `2adffdd9…` / `4b76a9de…` / `5d480635…` |
| panel R2 / R6 | `957bbe00…` / `2c77c5a6…` |
| sidebar R2 / R6 | `0fa5c5ca…` / `a835b2d5…` |
| status R2 / R6 | `3bff8ae6…` / `85b7aa26…` |
| prior report (R6 window) | `94eb43fd2bfce5a5a57ab02dfb5994aea129e30a`; MD `0e48e7e2…`, JSON `fc9efad2…` |
| prior Qt report | `530c3f12c3231c290a79ac1d65f3bfdbffa5330a`; OFFSCREEN `739b78d8…`, X11 `33acbb38…` |
| control report (R2 observation) | `3cd394fe706e79030e67fa01e20842ef753aeca1`; MD `89acbab8…`, JSON `71a35197…` |
| ancestry.txt SHA-256 | `8ebf96736c33986828adb40212ffebc3aaa07040c013e199bbb2126c254d80cf` |
| Время | `started_at_utc=2026-12-31T18:22:40Z`; VM `18:37:15–18:49:31Z` (736 с); гость `18:38:50–18:49:22Z`; `finished_at_utc=2026-12-31T18:57:52Z` |

## Привязка, ancestry, входы, окружение

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `240581e5…`; от цели `0←139`, от R2-основы — `0←79`; бандл `960feadd…` проверен, один
  head, родитель подтверждён. Изменён только `tests/test_subscription_pipeline.py`
  (`60ef2732…` → `f435f001…`); поставка, `panel.py`, `status.py`, `sidebar.py`,
  `release_subscription_prefix.py` не менялись.
- **ANCESTRY=PASS:** `rollback 7edb9312… 137 77`; `window bbdcb44e… 138 78`;
  `visibility 240581e5… 139 79` (`8ebf9673…`).
- **INPUTS=PASS (10 строк, 11 файлов):** `baseline.tar.gz` `2adffdd9…`, `r6.tar.gz`
  `4b76a9de…`, `r6.sha256` `5d480635…`, `candidate.tar` `2bef265f…`, `parent.tar`
  `a312ad9b…`, `delta`, `delta5`, `names`, `prior-OFFSCREEN.xml` `739b78d8…`,
  `prior-X11.xml` `33acbb38…`; `sources.sha256` `12aa3026…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест `cac36309…`; `-nic none`, только
  `lo`, вход только для чтения; сеть не использовалась, пакеты не устанавливались.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8`.
- **PREFIX_R2=PASS / PREFIX_R6=PASS:** списки девяти модулей до и после совпали:
  R2 `16b56413…` (до/после), R6 `8defa884…` (до/после); `PANEL=PREFIX` дважды в каждой
  фазе (`957bbe00…` для R2, `2c77c5a6…` для R6).

## Фазы: RC, случаи, первое отклонение

| Фаза | RC | Всего | Прошло | Упало | Время | Первое отклонение |
| --- | --- | --- | --- | --- | --- | --- |
| `R2-OFFSCREEN` | **1** | 6 | 0 | 6 | 27,78 с | `[0-live]` строка 460: лишняя `manual:0` в «Все» |
| `R2-X11` | **1** | 6 | 0 | 6 | 30,21 с | то же |
| `R6-OFFSCREEN` | **1** | 50 | 44 | 6 | 202,04 с | то же (новые 6; 44 прежних прошли) |
| `R6-X11` | **1** | 50 | 44 | 6 | 230,10 с | то же |

- **Первое отклонение:** `tests/test_subscription_pipeline.py:460`:
  `assert groups() == dict(zip(names, catalog, strict=True))`;
  фактически `{'main': 125/15, 'backup': 1, 'manual': 0}`, ожидалось
  `{'main': 125/15, 'backup': 1}`. Лишняя пустая группа `manual` (0 элементов) есть и
  на R2, и на R6; падают все шесть новых случаев в обоих режимах.
- **`PRIOR_OFFSCREEN` / `PRIOR_X11`:** контракт не дошёл до печати `PRIOR_*` (остановился
  на `steps.log`); ручная сверка XML: в каждом режиме 44 прежних ключа, все passed,
  `panel_switch`/`hidden_inventory`/`hidden_transition`/`first_return` совпали с прежними
  XML (44/44).
- **CONTRACT=FAIL:** `AssertionError` на строке 9: `steps.log` содержит четыре `RC=1`
  вместо `RC=0`; `visibility`-свойств в XML — 0.

## Видимость: что наблюдалось до первой ошибки

| Ключ | строк main / мобильных | строк второй | ответы 1-й / 2-й | «Отвечают» R2 / R6 | «Все» факт | «Все» тест | поиск/переключатель/выбор |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `0-live` | 125 / 0 | 1 | 15 / 1 | 2 / 2 | 3 (main, backup, **manual:0**) | ожидалось 2 — **FAIL** | не измерено |
| `0-stale` | 125 / 0 | 1 | 15 / 0 | 1 / 2 | 3 (main, backup, **manual:0**) | ожидалось 2 — **FAIL** | не измерено |
| `0-waiting` | 125 / 0 | 1 | 15 / 0 | 1 / 2 | 3 (main, backup, **manual:0**) | ожидалось 2 — **FAIL** | не измерено |
| `110-live` | 15 / 110 | 1 | 15 / 1 | 2 / 2 | 3 (main, backup, **manual:0**) | ожидалось 2 — **FAIL** | не измерено |
| `110-stale` | 15 / 110 | 1 | 15 / 0 | 1 / 2 | 3 (main, backup, **manual:0**) | ожидалось 2 — **FAIL** | не измерено |
| `110-waiting` | 15 / 110 | 1 | 15 / 0 | 1 / 2 | 3 (main, backup, **manual:0**) | ожидалось 2 — **FAIL** | не измерено |

- **«Отвечают»:** подтверждено до падения — R2: 2 группы при `live` и 1 группа при
  `stale`/`waiting` (вторая подписка без свежего ответа не образует раздел); R6: 2 группы
  во всех случаях. Это отвечает на вопрос о **единственном разделе** во встроенном
  интерфейсе: он возникает на R2 (старая версия) при двух настроенных подписках и
  отсутствии свежего ответа у второй; на R6 видны оба раздела во всех случаях.
- **«Все»:** в обеих версиях фактически **3** группы (`main`, `backup`, пустая `manual:0`),
  тест ожидает 2; это первое расхождение.
- **Одна подпись на закрытом переключателе:** по контрольной ветви и прежнему наблюдению
  R2 — одна подпись (`main`) при двух настроенных подписках; R6 — две
  (`1/2 · main`, `2/2 · backup`). В этом прогоне проверка не достигнута (остановка на
  «Все»), поэтому в таблице и JSON поля закрытого переключателя, popup, выбора второй,
  поиска и строк второй подписки помечены как **не измеренные**.
- **Не суммируем повторы:** уникальных случаев R2 — 6, R6 — 50 (44 прежних + 6 новых);
  OFFSCREEN и X11 — повторные прогоны одних и тех же 6/50, а не дополнительные случаи.
- **Гипотеза о причине:** новая проверка ожидает в «Все» ровно две группы, но фактический
  `ServersPage` в обеих версиях показывает пустую группу `manual`; это либо лишняя пустая
  группа в UI, либо неполное ожидание теста. Ожидания тестов не изменялись; вопрос требует
  решения владельца/разработчика.

## Выходы и SHUTDOWN

- **18 выходов** (`environment.txt`, `DELTA-R2-R6.log`, `stage-R2.log`, `stage-R6.log`,
  `steps.log`, `contract-check.log`, `R2/R6-modules-before/after`, `R2/R6-OFFSCREEN/X11`
  `.xml/.log`) и `SHA256SUMS` (18 строк, SHA-256 `d1beb005…`) присутствуют; `SHA256SUMS`
  проверен. `contract-check.log` `4edafde9…` зафиксировал первое отклонение контракта.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=736`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `VIS_INNER_RC=1`,
  `VIS_END_UTC=18:49:22Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.
- **Локальные поправки:** не требовались; ожидания тестов и команды не изменялись; все
  четыре фазы выполнены, свидетельства остальных фаз сохранены.

## Границы

Только временные префиксы, синтетические данные и автономная VM; рабочий шлюз не
открывался. `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Причина
конкретного наблюдения на рабочем шлюзе остаётся открытой; здесь воспроизведено только
синтетическое состояние.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (137/77, 138/78, 139/79),
`INPUTS=PASS`, `ENVIRONMENT=PASS`, `DELTA_R2=PASS`, `PREFIX_R2=PASS`, `PREFIX_R6=PASS`,
`R2-OFFSCREEN=FAIL` (0/6), `R2-X11=FAIL` (0/6), `R6-OFFSCREEN=FAIL` (44/50),
`R6-X11=FAIL` (44/50), `PRIOR_OFFSCREEN=MATCH_MANUAL`, `PRIOR_X11=MATCH_MANUAL`,
`CONTRACT=FAIL`, `SHUTDOWN=PASS`, **`OVERALL=FAIL`**. Первое отклонение — лишняя пустая
группа `manual` в «Все» (3 группы вместо ожидаемых 2) на обеих версиях; новые 6 случаев не
проходят, 44 прежних на R6 проходят. Для установки R6 на рабочий шлюз по-прежнему нужно
отдельное решение владельца, новая строгая проверка и свежая сверенная копия.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `candidate.tar` | `2bef265fd1b2121f61b7af1ed7e2580371de5053da235f47335bd8b2ebc4601f` |
| `delta` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta5` | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `a312ad9bbff51f41650c99b5e32afbf1847d2dd07dc1759d7689c025bc5ac8b8` |
| `prior-OFFSCREEN.xml` | `739b78d805a195854c2e1a2c6f80c25d7bd15d1102cbd251873a8e7b4b51c8eb` |
| `prior-X11.xml` | `33acbb38bdc0507688f5f1d1a2b42e64027d9e6e296ffb9092533715625af44a` |
| `r6.sha256` | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `r6.tar.gz` | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |

## 18 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `DELTA-R2-R6.log` | `49980a7430cb57a5dc08ab00829a146ff269f07f81a4ee8e2f9aa19d102c8b19` |
| `R2-OFFSCREEN.log` | `0a405ab9fda4a16453d22605cd4e0fce2c5b7175d88c2203fd7a228d9288123c` |
| `R2-OFFSCREEN.xml` | `7832f46336a07595560d6603c869a396c402a06c192e4650c1bd1d4c9520a8a5` |
| `R2-X11.log` | `6900a32df9cc073609a4b62ad55f6bd71639b87c168886e6e3e4cf65cd116050` |
| `R2-X11.xml` | `2513ec20f64257312a57b8300c9d105a788722cea6036d679f963872e1b9ef88` |
| `R2-modules-after.sha256` | `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` |
| `R2-modules-before.sha256` | `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` |
| `R6-OFFSCREEN.log` | `6423a7ee7298b603246d2f42720472aba7d46e5fb868e4b24803f3d5351518b6` |
| `R6-OFFSCREEN.xml` | `607bf91e1caf28fd11e86c535dc1ac3969a83c27ceadad6b89d5a1f24892e667` |
| `R6-X11.log` | `89e9c8561a5f4a27fff730241f2c14cd7320b8e07615591f3f265dd44ceee0c7` |
| `R6-X11.xml` | `9cefa4cfa5578558522fbe879bb70e1a62acdc7b8e58f879b657f355191b4901` |
| `R6-modules-after.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `R6-modules-before.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `contract-check.log` | `4edafde90a7a0e1ad99aec27d4f038e551b88d7b08c85b3513d015f47f34479d` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `stage-R2.log` | `d0b6426f7b4b7b4554523569b26c99049b24f912a51ce0ab21c1ec61602cb81c` |
| `stage-R6.log` | `d36b149fb16ff37797f23f100a65ea84ac2b7e755e17a1f6a4dca0de044005f3` |
| `steps.log` | `00d9527f7d11969c4e3e6147e0284b3b8531a35fc9bb6f91169939b416ea0cdd` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `d1beb0056ee38f57f24a2c4f98b66b33af5bfcbbbadafc4e63edc21cb12fe65b` |
| `sources.sha256` / `ancestry.txt` | `12aa3026b84c2360c8ebab7809e4717476f28b66ff7ed5984c478beab70cfcc0` / `8ebf96736c33986828adb40212ffebc3aaa07040c013e199bbb2126c254d80cf` |
| `A.log` / `B.log` / `vm-serial.log` | `74d67499187b20cccf956b960b177658ea5ca44f261a1ef6095428db74c189a6` / `a52ba1e6cd570dfca12e6f5ead55416425e1046b28dba7b692610aaba003a46e` / `7257eb4b14b98018ebcb61ebe4d883f0b4cd16e3a8fd913feb2d2b3518c5a882` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `65c827d16de2d7b69a85dbd563d72e8bb5ccd23a61ce747c339d44ece5ad6c34` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `panel.py` R2 / R6 | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` / `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` |
| `sidebar.py` R2 / R6 | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` / `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| `status.py` R2 / R6 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` / `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| Списки 9 модулей R2 до/после | `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` / `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` |
| Списки 9 модулей R6 до/после | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` / `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `test_subscription_pipeline.py` кандидат / родитель | `f435f001d78fce06aa06d59c28b9282a126b5839eba61633308ab735004eabb5` / `60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751` |
| `release_subscription_prefix.py` | `a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d` |
| Прежний отчёт MD / JSON | `0e48e7e2e8f6f5de80a55244fa63d9efbf63b53ac74bf886167d793009432237` / `fc9efad232a1b6e1eab98ad3b9cb468c4ef30f2c067df039833f7fda5d650a08` |
| R2 control report MD / JSON | `89acbab825bbf077d5a8637988004ae22513380666592d8ead06a94fddb76815` / `71a35197a2f82914bd36811b6a322d107fd7711877044996a0e2f89d7bc3f737` |
