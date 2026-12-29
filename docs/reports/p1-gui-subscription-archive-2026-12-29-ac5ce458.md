# ThinkCentre · P1 · Подписки и выбор источника из установленного архива R4 (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM Noble дважды собран архив **R4** `d26f2038…`
размером **2 232 428** байт; оба сбора совпали побайтно, sidecar `cc11330e…`, сборка
воспроизводима. Пересобранный из закреплённого `source_r3` архив **R3** совпал с принятым:
`9a4f7fac…`, 2 231 833 байта, sidecar `b3f87f62…`. Дельта R4 проверена к базе v0.2.0
(39 файлов), R2 (7) и R3 (6); манифест обоих префиксов — **MANIFEST=MATCH FILES=636**,
модули до и после тестов не изменились. Временный префикс **R3** воспроизвёл ровно две
ожидаемые причины расхождения (`1/2` отсутствует; пустая подписка скрыта — `KeyError:
'backup'`) при прошедшем WINDOW-контроле; **R4** прошёл **TARGET 8/8, LISTING 13/13,
BUILTIN 3/3, ACCESS 2/2, DASHBOARD 106/106, SIDEBAR 44/44, WINDOW 9/9, MAP 1/1, X11 18/18,
STATUS 5/5** — **183 уникальных идентификатора** (178 Qt + 5 STATUS), пропусков нет;
`PRIOR_DASHBOARD 106`, `PRIOR_WINDOW 9`, `CONTRACT_CHECK=PASS`. Окружение совпало с принятым
стендом, образ не изменён, гость штатно выключен. Рабочий шлюз и окно не затрагивались:
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-gui-subscription-archive-2026-12-29-ac5ce458` |
| task_sha / task_sha256 | `dc81c79ad66f71202f291575f4f9d70c490d79c3` / `b8b6cff16dbd75799353b580939b0d272069cf6bc282227b09e1ed475cbb3248` |
| candidate / parent | `ac5ce458bd8874253071b2667b869bfea3d17c68` / `71c85e435fd675504385b784789e14ffb08782b5` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/gui-subscription-archive-20261229` / `002fff6b3748cf56f610ed7358e457fe723baf79c76948df1fc6f627aee9b4db` |
| candidate_tar / parent_tar | `44d0653255481a10235207cbf2bc7f6b7916e6e02d5c547a503b36e77bdea7d2` / `6a53e7f94be9ff865b1f22036400ff2e9311b955c67d4a2ec49b02ab5914b8e0` |
| files / gui / delta / names / qt | `1cfe9f84…` (1) / пусто (`e3b0c442…`) / `eee1e64b…` (7) / `5c363e68…` (39) / `ca19f63c…` (6) |
| prior_report_sha / MD / JSON | `53f65afc2fe198f08a465b9722555dec61cabc9e` / `550ca569ceb267b6e238c9a33aaf55435b25d9ea8767c973ce6648c81a110990` / `265b6d991c311040f70c85d2691ccde47a3a66dbe13dfdaffce8dce295bf8534` |
| Время | `started_at_utc=2026-12-29T23:23:00Z`, VM `23:25:48–23:39:11Z`, `finished_at_utc=2026-12-29T23:42:34Z` |

## Привязка и входы

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `ac5ce458…`; от цели
  `0←105`, от R2-основы `cf36f302…` — `0←45`, от `source_r3` `e5eff151…` — `0←21`. Кандидат
  меняет только `docs/helpers/release_subscription_prefix.py`; гуи/поставка относительно
  родителя не менялись; Qt-диф к `source_r3` — 6 файлов (`qt`), R2→R4 — 7 (`delta`),
  к цели — 39 (`names`); старые сборщики/тесты не изменены; бандл, архивы, пины и прежние
  отчёты сверены.
- **INPUTS=PASS:** **11** входов (без `sources.sha256`) — `candidate.tar` `44d06532…`,
  `parent.tar` `6a53e7f9…`, `source-r3.tar` `f413da0d…`, `baseline.tar.gz` `ae5c6b30…`
  (2 210 773 Б), `r2.tar.gz` `2adffdd9…` (2 231 692 Б), `DASHBOARD.xml` `464254bf…`,
  `WINDOW.xml` `d9e1abfc…`, `delta`, `names`, `qt`, `gui` (пуст); `sources.sha256`
  `73f08bbf…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; чистый оверлей, новый instance-id; `qemu-img
  check` без ошибок; исходный образ не изменён.
- **PACKAGES=PASS:** `OFFLINE_GUEST=PASS`, `PACKAGES=PASS`; хеш окружения `cac36309…`
  идентичен принятому стенду, расхождений нет.

## Сборка R3 и R4

- **REPACK_R3=PASS:** из `source-r3.tar` собран архив R3 `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b`
  (2 231 833 Б), sidecar `b3f87f62…`; совпал с принятым R3; `ARCHIVE=PASS`.
- **BUILD1=BUILD2=PASS, REPRODUCIBLE=PASS:** R4 собран из `candidate` и повторно из
  второго распакованного дерева; оба архива и sidecar совпали `cmp`:
  - R4: `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee`,
    **2 232 428** Б; sidecar `cc11330e…`.
  - R4 отличается от R3, R2 и базы v0.2.0.
- **DELTA_BASE=PASS:** 39 изменённых файлов (манифест 766).
  **DELTA_R2=PASS:** 7 файлов. **DELTA_R3=PASS:** 6 файлов (`qt`).
  Все три — `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=N`.
- **PREFIX_R3/R4=PASS:** временные префиксы развёрнуты штатным установщиком из R3 и R4;
  оба дали `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`. Сверка файлов
  `gui/listing.py`, `gui/pages.py`, `watch/status.py`, `_desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py`
  с распакованными деревьями прошла; `watch/status.py` — `85b7aa26…`; **хеши семи
  изменённых модулей R4 до и после тестов идентичны** (файл `71cb52f9…`); для R3 —
  `6c57e9bc…`. Модули R4:
  - `gui/listing.py` `df40dc03…`; `gui/pages.py` `d7cd319b…`; `watch/status.py` `85b7aa26…`;
  - `backend.py` `203c7943…`; `catalog.py` `c87938a3…`; `overview.py` `81e54496…`;
  - `sidebar.py` `9714079c…`.

## R3_COMPARE и R4

- **R3_COMPARE=PASS (ожидаемые 2 отказа + 1 успех):** из префикса R3:
  - picker: ожидалось `1/2 · … · отвечают 1`, получено `… · отвечают 1` — указатель `1/2`
    отсутствует;
  - builtin: `KeyError: 'backup'` — пустая подписка скрыта, пока группа не отключена;
  - WINDOW (`test_sidebar_source_note_reserves_wrapped_height`) — **passed**; прежний
    контроль пустого каталога R3 проходит.
  Ошибок импорта, зависимостей, фикстур или Qt нет; импорты подтверждены из префикса
  (`IMPORTS=PREFIX`); причины совпали с ожидаемыми.
- **R4:** `TARGET 8`, `DASHBOARD 106`, `SIDEBAR 44`, `WINDOW 9`, `MAP 1`, `LISTING 13`,
  `BUILTIN 3`, `ACCESS 2`, `X11 18`, `STATUS 5`; `R4_UNIQUE=183 QT=178 STATUS=5 X11=18`;
  пропусков нет. Штатный `CONTRACT_CHECK=PASS`; пересечения: TARGET∩DASHBOARD=2,
  TARGET∩LISTING=5, TARGET∩BUILTIN=1, X11∩WINDOW=2.
- **PRIOR_DASHBOARD=PASS 106; PRIOR_WINDOW=PASS 9** (прежние XML совпали по составу и все
  passed).
- **STATUS=PASS 5/5:** локальные сценарии панели и сводки R3, включая применённые строки
  **3/58** при сводке **5/243** в исходной фикстуре; карта и исключённый старый узел —
  MAP и X11 прошли; `TARGET` покрывает выбор второй подписки с 0 ответов, сохранение выбора
  после ответа, смену состава, подпись пустого каталога и отсутствие мобильных адресов в
  обычных строках.
- Отдельных ручных действий вне автоматизированных сценариев не выполнялось: перечисленные
  проверки подтверждены прошедшими фикстурными сценариями R4. Сетевых и управляющих
  запросов нет: гость без сети (только `lo`), сценарии работают на фикстурах; ответы и
  смена состава моделировались снимками.
- `steps.log`: `R3_COMPARE RC=1`, остальные десять фаз `RC=0`; `CONTRACT_CHECK=PASS`.

## Изоляция, сохранность и SHUTDOWN

- KVM, 4 vCPU, 4096 МБ, `-nic none`, входной диск ro, отдельный диск результатов, без
  общих каталогов; новый instance-id; тесты в одном сеансе обычного пользователя;
  `--prepare-offline-guest` только внутри офлайн-гостя. Хост-диски и данные шлюза не
  подключались.
- Два архива (R3 и R4), два sidecar, XML, журналы, stage/build-логи и модульные хеши
  сохранены в закрытом каталоге стенда; SHA архивов и sidecar измерены до и после — не
  изменились. Для R3/R4 приложены полные хеши семи модулей до/после.
- Гость выключен штатно: `QEMU_RC=0`, `SHUTDOWN=PASS` (`guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` без
  ошибок; принятый образ не изменён. Серийный журнал и результаты приватны.
- Следующий шаг — автономная сверка всего комплекта и репетиция возврата к R2 в VM;
  установка R4 требует отдельного решения владельца, строгого допуска и свежей проверенной
  резервной копии. Закончено после отчёта.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `73f08bbf8f6ab8a3f8ab559ad09cd4c10036e16917f74d336afabfbcfc25653f` |
| R3 архив / sidecar | `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` / `b3f87f62bf65abe263a8d8a96d3df1f5272dec9e9524d3b031094cba741ff741` |
| R4 архив / sidecar | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `archives.sha256` / `r4.size` | `6c47440b491a5d4c063824d4c6f4fbc08830cfbe6fe98abaff01aa4a0be078c0` / `48c154c139bf7dddaed0d7baba7ef2a02b2eb77f079beaf0544e97c0dc6a7e96` |
| `r3-stage.log` / `r4-stage.log` | `a1f1c216eb3e5f5174a7d63d42458518ad88cbf1fd51b93d222031f0a701594a` / `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `source-r3-build.log` / `candidate-build.log` / `second-build.log` | `16a8ec4460f75e0888735d6ee71450f992e1541119921ac96e781317d767625d` / `2872cce507c6d08770334b36f41802abc1ddc927f875950c7293db7d7a4a9563` / `ba2dc0624a1da352498a61a7cf7d50e350a4630cf32cba1593099edad6d4aa01` |
| `DELTA_BASE.log` / `DELTA_R2.log` / `DELTA_R3.log` | `5c28db742c2d7e803d3c4cf69f23459d4b7279246631be28f49f8f58152ab9b1` / `c596dc4f95710a34741890f009c4d1800c18bd9aaffab7331678536176076c9d` / `4768470f2420d60ecd142dc47b4bb105ee668856a374221708b7ba7e99e2d1fd` |
| `r4-modules-before/after.sha256`; `r3-modules-before/after.sha256` | `71cb52f9e05357adb2a51457d42d63b17af1a2142be0db5984a8d5cbac495632` (оба идентичны) / `6c57e9bc187398785325e390b9950d25e789943b7b01007c3f3bccc6af6d8018` (оба идентичны) |
| `R3_COMPARE.xml` / `TARGET.xml` / `LISTING.xml` / `BUILTIN.xml` / `ACCESS.xml` | `83ace5e8287e6718dc03b230d91a3834e0aabcee025101c68f38a1d9f7302e6a` / `bef3b05a3bcf4f52e23d1a964c1b4339309fe926c746636d056232793d9f0bb6` / `2d4130c5770f00dc5bdf176c2ae67208c6751e49de0352ba4210ebc03fd61e0d` / `4aebe42731b4d6c8601d89531c043fe9fe005281df4ded2e145150417fd1a42e` / `4c9b6d6f0a983c83e148c98ba407ccd0dba04f71ed7c4ef1c8ff6978fac6b8d5` |
| `DASHBOARD.xml` / `SIDEBAR.xml` / `WINDOW.xml` / `MAP.xml` / `X11.xml` / `STATUS.xml` | `dc2c1cbf6ba8e4f222e0ed4b9d6b3b1c00e4a048ac4fe40452d03507f01e4176` / `df24a826d4a53cccdbf26c02e61aae740eda1625ab3a026fe3831d5b29ed1077` / `64b589688e35f7aaf8dc47d928fc1839fde81b17610db5c353813e11f08fa23d` / `51c6b7b7ae27f3bcdba4a13a73268a94bd19837d700848b5e5e2cad9214fc7b2` / `470b65475d46da07160498564e66080d4f461d04b7c0436c9d055410f90d4dba` / `97ae69c15f44eb173edeea981e9e1cc8674fe9d3629a4475f9ad2bcdc82b1e20` |
| `steps.log` / `contract-check.log` | `9e40d6da5129aa9ebf839dc974182f75b6975964e1f5b7396db8f3a5fd5b921a` / `6ed03bdf5f4df06331dacaa5b7c534df6b3a5879085ec21ec41ee12d3a0a7a47` |
| `environment.txt` / `PACKAGES.log` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `B1.log` / серийный журнал | `16e51b0c178ce383d7f39e1977afd2df43e24deb79a7cb93abb85360dfe06178` / `647bcd431f750e76de394a3acbea0086dd5344761b4f2e379c38a729c2704f42` / `67199b05c1829a7fd74b5c37342721a1b130d47e6de63cafe07937e3ca7f0828` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `da96cd73cf3e1c14d5af83272ee5b5b58951ba895ce34a9497cb2b9b00511da9` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK_R3=PASS`, `BUILD1=PASS`, `BUILD2=PASS`, `REPRODUCIBLE=PASS`, `DELTA_BASE=PASS`,
`DELTA_R2=PASS`, `DELTA_R3=PASS`, `PREFIX_R3=PASS`, `PREFIX_R4=PASS`, `R3_COMPARE=PASS`
(2 ожидаемых отказа + 1 успех), `TARGET=PASS` 8/8, `LISTING=PASS` 13/13, `BUILTIN=PASS`
3/3, `ACCESS=PASS` 2/2, `DASHBOARD=PASS` 106/106, `SIDEBAR=PASS` 44/44, `WINDOW=PASS`
9/9, `MAP=PASS` 1/1, `X11=PASS` 18/18, `STATUS=PASS` 5/5,
`PRIOR_DASHBOARD=PASS` 106, `PRIOR_WINDOW=PASS` 9, `CONTRACT_CHECK=PASS`,
`SHUTDOWN=PASS`, **`OVERALL=PASS`**. R4 — `d26f2038…`, 2 232 428 Б, воспроизводим,
принят из архива без доступа к шлюзу. `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`. Установка R4 и возврат к R2 требуют отдельного решения владельца,
строгого допуска и свежей проверенной резервной копии.
