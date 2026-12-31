# ThinkCentre · P1 · Видимость двух подписок в Qt без отдельных ссылок на R2 и R6 (итог: PASS)

**Итог: PASS.** После исправления фикстуры тестового экземпляра (удалена отдельная ссылка
`manual`; код поставки не менялся) повторное сравнение прошло полностью. **R2 — 6/6** в
OFFSCREEN и X11, **R6 — 50/50** в OFFSCREEN и X11 (44 прежних + 6 новых). Все четыре
прежних XML с отказами совпали по ключам: ровно шесть новых случаев, падавших на
`manual:0`, теперь прошли (`RECOVERY_*=PASS FAILED_BEFORE=6 PASSED_NOW=6`); 44 прежних
случая совпали с прежними XML (`PRIOR_*=PASS CASES=44`). `CONTRACT=PASS R2_PAIRS=6
R6_PAIRS=50 OLD=44 NEW=6 COMPARISONS=6`. Свойства OFFSCREEN и X11 совпали в каждой
версии; различия R2/R6 — только число подписей закрытого переключателя (1 против 2) и
групп «Отвечают» при отсутствии свежего ответа у второй подписки (1 против 2). Сеть не
использовалась, POST=0, `SHUTDOWN=PASS`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-visibility-no-links-2026-12-31-58b32813` |
| task_sha / task_sha256 | `ee01469d65526eb323c9ddf1cf658098be683af1` / `c3b6b60c591efb760a589be1187bf6591c55deb2a6ed024dea2c7bbaea2c0aa3` |
| candidate / candidate_sha | `58b3281389036fa42a25a8b5f7aa589df1578e8a` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| parent | `240581e5d97cb537fb58252047ce863539d0061a` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-visibility-no-links-20261231` / `60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7` |
| candidate_tar / parent_tar / files | `fcc937e6…` / `2bef265f…` / `c52e6480…` |
| pipeline / parent_pipeline / prefix | `d3168e59…` / `f435f001…` / `a82e82d6…` |
| delta / delta5 / names | `f1fcd3e3…` / `5d86c257…` / `5c363e68…` |
| R2 / R6 / sidecar R6 | `2adffdd9…` / `4b76a9de…` / `5d480635…` |
| panel R2 / R6 | `957bbe00…` / `2c77c5a6…` |
| sidebar R2 / R6 | `0fa5c5ca…` / `a835b2d5…` |
| status R2 / R6 | `3bff8ae6…` / `85b7aa26…` |
| prior report (предыдущее сравнение) | `52d08e492d38189a3232866c3cf9ab7aa3ee8084`; MD `2624bb9a…`, JSON `1f6980d6…` |
| prior Qt report | `530c3f12c3231c290a79ac1d65f3bfdbffa5330a`; OFFSCREEN `739b78d8…`, X11 `33acbb38…` |
| control report (R2 observation) | `3cd394fe706e79030e67fa01e20842ef753aeca1`; MD `89acbab8…`, JSON `71a35197…` |
| ancestry.txt SHA-256 | `d1ae17cf0714a4cdd4b6f8bebd02ab3e73391b332aa4d65858c738b2a2cc9b43` |
| Время | `started_at_utc=2026-12-31T19:12:40Z`; VM `19:18:03–19:30:59Z` (776 с); гость `19:19:21–19:30:49Z`; `finished_at_utc=2026-12-31T19:44:15Z` |

## Привязка, ancestry, входы и исправление

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель `30bff0ad…`; кандидат `58b32813…`;
  от цели `0←140`, от R2-основы `0←80`; бандл `60349f4e…` проверен, один head, родитель
  подтверждён. Изменён только `tests/test_subscription_pipeline.py` (`f435f001…` →
  `d3168e59…`); поставка и helpers не менялись.
- **Исправление:** в тестовом экземпляре дополнительно очищается отдельная ссылка
  (`directory.panel.cfg.manual.links.clear()`), затем проверяются
  `state["links"] == []` и `state["sources"] == ["main","backup"]`; в picker отсутствует
  `sub:manual`. В «Все» теперь ровно две группы (`main`, `backup`), а не три с пустой
  `manual:0`. Остальные 44 случая используют прежнюю фикстуру.
- **ANCESTRY=PASS:** `window bbdcb44e… 138 78`; `visibility 240581e5… 139 79`;
  `no-links 58b32813… 140 80` (`d1ae17cf…`).
- **INPUTS=PASS (14 строк, 15 файлов):** `baseline.tar.gz` `2adffdd9…`, `r6.tar.gz`
  `4b76a9de…`, `r6.sha256` `5d480635…`, `candidate.tar` `fcc937e6…`, `parent.tar`
  `2bef265f…`, `delta`, `delta5`, `names`, `prior-OFFSCREEN.xml` `739b78d8…`,
  `prior-X11.xml` `33acbb38…`, `failed-R2-OFFSCREEN.xml` `7832f463…`,
  `failed-R2-X11.xml` `2513ec20…`, `failed-R6-OFFSCREEN.xml` `607bf91e…`,
  `failed-R6-X11.xml` `9cefa4cf…`; `sources.sha256` `f0d50f1a…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест `cac36309…`; `-nic none`, только
  `lo`, вход только для чтения; сеть не использовалась, пакеты не устанавливались.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8`.
- **PREFIX_R2=PASS / PREFIX_R6=PASS:** списки девяти модулей до/после совпали:
  R2 `16b56413…`, R6 `8defa884…`; импорт панели в каждой фазе подтверждён дважды
  (`957bbe00…` для R2, `2c77c5a6…` для R6).

## Фазы

| Фаза | RC | Случаев | Прошло | Время |
| --- | --- | --- | --- | --- |
| `R2-OFFSCREEN` | 0 | 6 | 6 | 34,33 с |
| `R2-X11` | 0 | 6 | 6 | 42,14 с |
| `R6-OFFSCREEN` | 0 | 50 | 50 | 221,83 с |
| `R6-X11` | 0 | 50 | 50 | 240,14 с |

- **PRIOR_OFFSCREEN / PRIOR_X11:** по 44 прежних случая, все совпали с прежними XML.
- **RECOVERY:** все четыре прежних XML с отказами имеют тот же набор ключей; в каждом
  ровно 6 failure (все содержат `manual`) — это шесть новых случаев; теперь все шесть
  прошли, остальные 44 были passed и остались passed.
- **CONTRACT=PASS:** `R2_PAIRS=6 R6_PAIRS=50 OLD=44 NEW=6 COMPARISONS=6`; свойства
  OFFSCREEN и X11 совпали в каждой версии; у R2/R6 различаются только `closed_labels`
  всегда и `responding_groups` при `stale`/`waiting`.
- **Локальные поправки:** не требовались; все четыре фазы прошли с первого запуска.

## Видимость без отдельных ссылок (6 сочетаний)

| Ключ | строк main / мобильных | отвечающих строк 1-й / 2-й | «Отвечают» R2 / R6 | «Все» R2 / R6 | поиск R2 / R6 | подписей закрытого R2 / R6 | источников списка R2 / R6 | строк 2-й в «Все» R2 / R6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `0-live` | 125 / 0 | 1 | 2 / 2 | 2 / 2 | 1 / 1 | 1 / 2 | 2 / 2 | 1 / 1 |
| `0-stale` | 125 / 0 | 0 | 1 / 2 | 2 / 2 | 1 / 1 | 1 / 2 | 2 / 2 | 1 / 1 |
| `0-waiting` | 125 / 0 | 0 | 1 / 2 | 2 / 2 | 1 / 1 | 1 / 2 | 2 / 2 | 1 / 1 |
| `110-live` | 15 / 110 | 1 | 2 / 2 | 2 / 2 | 1 / 1 | 1 / 2 | 2 / 2 | 1 / 1 |
| `110-stale` | 15 / 110 | 0 | 1 / 2 | 2 / 2 | 1 / 1 | 1 / 2 | 2 / 2 | 1 / 1 |
| `110-waiting` | 15 / 110 | 0 | 1 / 2 | 2 / 2 | 1 / 1 | 1 / 2 | 2 / 2 | 1 / 1 |

- **«Все»:** в обеих версиях ровно **2** группы (`main`, `backup`); пустой `manual` больше
  нет. **Поиск «NL»:** 1 группа (`main`); после очистки поиска снова 2.
- **«Отвечают»:** R2 — 2 группы при `live` и 1 при `stale`/`waiting` (вторая подписка без
  свежего ответа не образует раздел); R6 — всегда 2 группы. Это условие единственного
  раздела во встроенном интерфейсе: **R2 + отсутствие свежего ответа у второй подписки**.
- **Закрытый переключатель:** R2 — **1 подпись** (`main`) при двух настроенных подписках и
  одной скрытой; R6 — **2 подписи** (`1/2 · main`, `2/2 · backup`). Это условие одной
  видимой подписи: старый R2-интерфейс; R6 показывает обе подписи.
- **Раскрытый список и выбор:** в обеих версиях 2 источника (`sub:main`, `sub:backup`),
  `sub:hidden` и `sub:manual` отсутствуют; выбор клавиатурой (Down+Return) переводит на
  вторую подписку; после выбора в «Все» ровно **1** строка второй подписки, даже при нуле
  её свежих ответов; мобильные строки (0/110) заблокированы; 0 POST.
- **R2 vs R6:** все поля совпали, кроме `closed_labels` (1 против 2) и `responding_groups`
  при `stale`/`waiting` (1 против 2); при `live` различается только `closed_labels`.

## Выходы и SHUTDOWN

- **18 выходов** (`environment.txt`, `DELTA-R2-R6.log`, `stage-R2.log`, `stage-R6.log`,
  `steps.log`, `contract-check.log`, `R2/R6-modules-before/after`, `R2/R6-OFFSCREEN/X11`
  `.xml/.log`) и `SHA256SUMS` (18 строк, SHA-256 `2cb4bdd9…`); все проверены.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=776`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `NL_INNER_RC=0`,
  `NL_END_UTC=19:30:49Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не изменён.

## Границы

Только временные префиксы, синтетические данные и автономная VM; рабочий шлюз остаётся на
R2. `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Причина конкретного наблюдения на рабочем
шлюзе остаётся открытой; здесь воспроизведено только синтетическое состояние.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (138/78, 139/79, 140/80),
`INPUTS=PASS` (14 строк, 15 файлов), `ENVIRONMENT=PASS` (сеть не использовалась),
`DELTA_R2=PASS` (766/8), `PREFIX_R2=PASS`, `PREFIX_R6=PASS`, `R2-OFFSCREEN=PASS` 6/6,
`R2-X11=PASS` 6/6, `R6-OFFSCREEN=PASS` 50/50, `R6-X11=PASS` 50/50,
`PRIOR_OFFSCREEN=PASS` 44, `PRIOR_X11=PASS` 44, `RECOVERY=PASS` (6/6 во всех фазах),
`CONTRACT=PASS`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Удаление отдельной ссылки в тестовой
фикстуре устранило пустую группу `manual`; шесть прежних отказов прошли, 44 прежних случая
не изменились. Одна подпись на закрытом переключателе — особенность R2 (1 против 2 на R6);
один раздел «Отвечают» — R2 при отсутствии свежего ответа у второй подписки. Для установки
R6 на рабочий шлюз по-прежнему нужно отдельное решение владельца, новая строгая проверка и
свежая сверенная копия.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `candidate.tar` | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| `delta` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta5` | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| `failed-R2-OFFSCREEN.xml` | `7832f46336a07595560d6603c869a396c402a06c192e4650c1bd1d4c9520a8a5` |
| `failed-R2-X11.xml` | `2513ec20f64257312a57b8300c9d105a788722cea6036d679f963872e1b9ef88` |
| `failed-R6-OFFSCREEN.xml` | `607bf91e1caf28fd11e86c535dc1ac3969a83c27ceadad6b89d5a1f24892e667` |
| `failed-R6-X11.xml` | `9cefa4cfa5578558522fbe879bb70e1a62acdc7b8e58f879b657f355191b4901` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `2bef265fd1b2121f61b7af1ed7e2580371de5053da235f47335bd8b2ebc4601f` |
| `prior-OFFSCREEN.xml` | `739b78d805a195854c2e1a2c6f80c25d7bd15d1102cbd251873a8e7b4b51c8eb` |
| `prior-X11.xml` | `33acbb38bdc0507688f5f1d1a2b42e64027d9e6e296ffb9092533715625af44a` |
| `r6.sha256` | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `r6.tar.gz` | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |

## 18 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `DELTA-R2-R6.log` | `49980a7430cb57a5dc08ab00829a146ff269f07f81a4ee8e2f9aa19d102c8b19` |
| `R2-OFFSCREEN.log` | `afd16e1f9c8c64e7bc2d065e729fe0726bb529027675df82d99db05846397a01` |
| `R2-OFFSCREEN.xml` | `bfb17d8c2365c5b6b20d1c3731bf822adf632ade8fac48e84b8fe5520f57f23c` |
| `R2-X11.log` | `3d3f4ff6b94992ba46378ba491c8c59ecb7d9f3614774e7bd720266ac7e5808d` |
| `R2-X11.xml` | `2705dcaecf4a8b0cc1683c842ba7678a7415ddf4233a261868e146b240155ec4` |
| `R2-modules-after.sha256` | `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` |
| `R2-modules-before.sha256` | `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` |
| `R6-OFFSCREEN.log` | `8c47c3264273ab93d62282c73f6bec7283d305c4ec24cece24cb8d8cb8407762` |
| `R6-OFFSCREEN.xml` | `b7e89af5fe9b8355885af19eb2f35e29be81f902bcb5e65023b4ec040989f5bb` |
| `R6-X11.log` | `1d2783067ab2c27a7219185dbda0973ba2a5ffb1aece5c0116273705cb13aac5` |
| `R6-X11.xml` | `87bd6fe3866b75a040ea8416eedc207bf2fc97aaefdb4d8af846fad09b6d531e` |
| `R6-modules-after.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `R6-modules-before.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `contract-check.log` | `c6703658552ea744f7eb17a589d023773bd9cf9d11081789d19ab3f3e03671a1` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `stage-R2.log` | `d0b6426f7b4b7b4554523569b26c99049b24f912a51ce0ab21c1ec61602cb81c` |
| `stage-R6.log` | `d36b149fb16ff37797f23f100a65ea84ac2b7e755e17a1f6a4dca0de044005f3` |
| `steps.log` | `9e8c74959f1f2c06c2e6f11978a838fba38eb8674bdf8ddc127be60ebe114057` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `2cb4bdd9c22df6b6f6f63b5ae877c5664afcaae9d0c838466944889c7e8f3be4` |
| `sources.sha256` / `ancestry.txt` | `f0d50f1a2bcf8a51c1a4ad469de96ef2baa0dfd81af19a90a98609f9d4dab688` / `d1ae17cf0714a4cdd4b6f8bebd02ab3e73391b332aa4d65858c738b2a2cc9b43` |
| `A.log` / `B.log` / `vm-serial.log` | `40f4a9ee68679f2dd462dcb1b37f50ca0626453f1f393f856a4db6c0d6543add` / `d680101ec0f83ad6c80490a18df0c8880522533a97dd8442d804b8d2395ed2d9` / `f7c841f96f41d1bc791ef0a657ddac2aeb8b20e4bb82c40f80ea38d20dcccefc` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `6e71426162275b7efa949dd96bc5a9528898b996985a6afbc8a20bfad6eef764` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `panel.py` R2 / R6 | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` / `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` |
| `sidebar.py` R2 / R6 | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` / `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| `status.py` R2 / R6 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` / `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| Списки 9 модулей R2 до/после | `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` / `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` |
| Списки 9 модулей R6 до/после | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` / `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `test_subscription_pipeline.py` кандидат / родитель | `d3168e59f7f9d3fa591f4b6cda0485fbc256398f3b131cfacee3df7a627b2f26` / `f435f001d78fce06aa06d59c28b9282a126b5839eba61633308ab735004eabb5` |
| `release_subscription_prefix.py` | `a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d` |
| Прежний отчёт (сравнение) MD / JSON | `2624bb9a55455e06256486a5085defdeccc4b6accc30ff34100dc60feb2e307c` / `1f6980d61850d771e047ccd48b08c508022b8f443c9b707d1933f1f00cd9ded9` |
| R2 control report MD / JSON | `89acbab825bbf077d5a8637988004ae22513380666592d8ead06a94fddb76815` / `71a35197a2f82914bd36811b6a322d107fd7711877044996a0e2f89d7bc3f737` |
