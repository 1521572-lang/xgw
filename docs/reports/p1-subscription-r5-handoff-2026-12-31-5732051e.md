# ThinkCentre · P1 · Проверка выгрузки бандла для заданий R5 (итог: PASS)

**Итог: PASS.** Новый помощник `release_handoff_bundle.py` (`644126c0…`) выгружает бандл из
указанного коммита Git, сверяет SHA-256 ТЗ и бандла, проверяет Git и единственный ref/кандидата
и публикует файл только после всех сверок. В A выполнены **4 выгрузки**: текущая
(`5732051e…` → `02a7ef83…`) и **три прежних** (`backup`, `window`, `pair`) — все побайтно
совпали с Git (`PREVIOUS_EXPORTS=PASS COUNT=3`); **повторная запись отклонена**
(`HANDOFF=BLOCKED FileExistsError`, RC=2, `DUPLICATE=REJECTED ORIGINAL=MATCH`). В одноразовой
офлайн-VM: **CONTRACTS 12/12** за 15,09 с (8 отказов при неверной привязке, отсутствие
бандла, повреждённый бандл с совпадающим хешем, существующий файл), **PRIOR_XML=PASS
602/602** (включая 16 backup и 10 window), Git **2.43.0**, окружение `cac36309…`.
**Проверки R5 по предыдущему отчёту приняты на стенде** (602 проверки, `bab871aa…`);
повторный прогон 602 не требовался. 24 источника, 2 изменённых файла стенда; рабочий шлюз
не затрагивался, `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r5-handoff-2026-12-31-5732051e` |
| task_sha / task_sha256 | `c1533ac09c991b0b4d324801222c07d019d42afb` / `6176aa20ad341bd8d9ce4407f1a3614c09e5051945249aee39e8b6e2f96ba834` |
| candidate / candidate_sha | `5732051eb55abf13ee384f1b6a8ad763d9ce9c8e` / `5732051eb55abf13ee384f1b6a8ad763d9ce9c8e` |
| parent | `c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-handoff-20261231` / `02a7ef837362ee72db785829e0ae6ef3eedf6301def0855a3164bb1dc06bfe4e` |
| candidate_tar / parent_tar / files | `55ce602c…` / `8aee450b…` / `dbb0b151…` |
| exporter / export_tests | `644126c0…` / `3b26972c…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior report (MD/JSON) | `bab871aaf1417af77c34c9e191457ca048699471` / `bd6debac…` / `21fb1cc0…` |
| prior contracts XML (602) | `9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856` |
| Время | `started_at_utc=2026-12-31T02:32:30Z`, VM `02:34:06–02:36:55Z` (169 с), гость `02:36:07–02:36:40Z`, `finished_at_utc=2026-12-31T02:38:45Z` |

## Привязка, входы, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** цель — `30bff0ad…`; ветка кандидата — `5732051e…`;
  от цели `0←126`, от R2-основы `cf36f302…` — `0←66`; родитель — `0←125` / `0←62`.
  **Примечание:** карточка указывает для родителя 125/65; измерено 125/62 от
  `cf36f302…` (как и в предыдущих заданиях, где родитель давал 62); от цели 125 совпало.
  Изменены ровно два файла стенда — `docs/helpers/release_handoff_bundle.py`,
  `tests/test_release_handoff_bundle.py`; поставка R5 не менялась (`delta` 7, `delta4` 1,
  `names` 39); 24 контрольных источника, бандлы и отчёты сверены; `PINS` сошлись.
- **HANDOFF / PREVIOUS_EXPORTS / DUPLICATE:** текущая выгрузка и три прежних (таблица ниже)
  побайтно равны `git show <task>:<bundle>`; у каждой один head и проверен родитель;
  повторный вызов на существующий `code.bundle` вернул RC=2 `HANDOFF=BLOCKED FileExistsError`,
  исходный файл не изменён (`DUPLICATE=REJECTED ORIGINAL=MATCH`).
- **INPUTS=PASS (6):** `candidate.tar` `55ce602c…`, `delta`, `delta4`, `names`, `prior.xml`
  `9b0dfae5…` (602), `sources.sha256` (5 строк + сам файл = 6)
  `4747b8b2977905fccbebcbd32830d29636cf12e1ae797246b8970eb60f49faf4`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` без дополнительных пакетов; манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; **Git 2.43.0**;
  `-nic none`, только `lo`, вход только для чтения, новый instance-id.

## Три прежних задания R5

| Задание | Task SHA | Кандидат | SHA-256 бандла | Побайтно с Git |
| --- | --- | --- | --- | --- |
| `backup` | `1d71e3e6a21483c01136b27a0d57a9cc30204ec9` | `c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a` | `e610552dba7a1c83d38ff2983199d48f431fa902ce6456c48fee713dbf80f6f4` | да |
| `window` | `8dd3df0b1e142d5e6f6149ee5505e14da8d0c517` | `9ba0abea33a1797769f4beb09840fb03ce104977` | `98591fdc77103c17d8133c05a7771fdddb344d5d3a3b8aa20f3da777b8e8c24e` | да |
| `pair` | `b3761657d3733bd9652a1c010da9df23c52cf469` | `370418b0ece3185c90b64be255482cd414a59511` | `bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579` | да |

- Все три выгрузки побайтно совпали с Git (`cmp`), `git bundle list-heads` содержит
  единственный head, родитель каждого кандидата подтверждён; текущая выгрузка —
  `5732051e…` / `02a7ef83…` / `refs/heads/codex/subscription-r5-handoff-20261231`.

## CONTRACTS 12/12 и PRIOR_XML 602/602

- **CONTRACTS=PASS TOTAL=12** (15,09 с): `test_export_reads_the_pinned_commit_even_when_checkout_differs` 1,
  `test_export_rejects_bad_binding_without_publishing` **8**,
  `test_missing_bundle_stops_before_verification` 1,
  `test_invalid_bundle_with_matching_digest_is_not_exported` 1,
  `test_existing_export_is_never_overwritten` 1.
- **Причины отказов (8 неверных привязок):** `COMMIT_PIN_INVALID` (`task=HEAD`),
  `HANDOFF_PATH_INVALID` (`card` с `..`, `bundle` абсолютный путь), `CARD_SHA256_MISMATCH`,
  `BUNDLE_SHA256_MISMATCH`, `DIGEST_PIN_INVALID` (`bundle_sha256=short`),
  `BUNDLE_HEAD_MISMATCH` (`candidate=0*40`, чужой `ref`); **отсутствие бандла** — ошибка до
  проверки, файл не создан; **повреждённый бандл с совпадающим SHA** — ошибка `bundle
  verify`, файл не создан; **существующий файл** — `FileExistsError`, старые байты целы.
- **PRIOR_XML=PASS PREVIOUS=602/602** (BACKUP=16, WINDOW=10): прежний XML `9b0dfae5…`
  (602, все passed), ключи не пересекаются с 12 новыми; 12 новых проверок используют
  локальные тестовые репозитории в TMPDIR без внешних адресов. **Прежние 602 проверки R5
  приняты на стенде по отчёту `bab871aa…` и не перезапускались.**

## SHUTDOWN и границы

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=169`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5HAND_INNER_RC=0`,
  `R5HAND_END_UTC=02:36:40Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы:** только Git/локальные тестовые репозитории в офлайн-VM; `-nic none`, без
  `sudo`, без запуска служб, nspawn, установки или отката на рабочем шлюзе. Рабочий шлюз
  остаётся на R2: `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
  `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`,
  `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
  `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML,
  журналы и пути не публикуются.
- **Локальные поправки:** только удаление строк-разделителей разметки при извлечении B
  (первый запуск дал RC=127); содержимое команд, пины и тесты не менялись. A и C выполнены
  как в карточке.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `PREVIOUS_EXPORTS=PASS` (3/3),
`DUPLICATE=REJECTED`, `INPUTS=PASS`, `ENVIRONMENT=PASS`, `CONTRACTS=PASS` 12/12,
`PRIOR_XML=PASS` 602/602, `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Помощник выгрузки проверен
на текущем и трёх опубликованных заданиях R5, отказы при неверной привязке, отсутствии,
повреждении и повторной записи подтверждены; прежние проверки R5 приняты на стенде.
Установка R5 на рабочий шлюз по-прежнему требует отдельного решения владельца, новой
строгой проверки и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `candidate.tar` | `55ce602c781c67856f365698748edea505cc4810b4f883972c0a2a8be36ae103` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `prior.xml` | `9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856` |

## Выходы VM (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `SHA256SUMS` | `335d113013eada5d1c886f4aef0aa026279dfb2f4f541786a6901d0afc7ece65` |
| `contract-check.log` | `223b8636f08abb3c44036eda7859fdf5decf872abb53631a5ffb137f4ac11571` |
| `contracts.log` | `c667c5443daf85298a03ca5ddd1b36804aa06fbdaede87c101350793756e7368` |
| `contracts.xml` | `cdea1eda3b8128405b2eda1be233ac462a753dc2100699bc3f44cf739687b2f9` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `prior.xml` | `4747b8b2977905fccbebcbd32830d29636cf12e1ae797246b8970eb60f49faf4` / `9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856` |
| `A.log` / `B.log` / `vm-serial.log` | `9ff8d32041af26bffdf668304bc34a4f3d72531956b28875d05287eb795b191b` / `562e5aeed7d9d0b9b809ca743139d10cff1fbfc60c111057168e0b0a573946b8` / `aa6637f1b4069a9e49e1ad19d62ad054f5d57644b66bc55c1148d7820dc81612` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `6c6be78a841de747950675c41b090ce2432c7a99efab9114cd7436674970a761` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `release_handoff_bundle.py` / `test_release_handoff_bundle.py` | `644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613` / `3b26972caf9a99414b8389d5956725a67b1d11e0cda9cfab9c65c655845f71dc` |
| `SHA256SUMS` / `sources.sha256` | `335d113013eada5d1c886f4aef0aa026279dfb2f4f541786a6901d0afc7ece65` / `4747b8b2977905fccbebcbd32830d29636cf12e1ae797246b8970eb60f49faf4` |
| Бандлы: текущий / backup / window / pair | `02a7ef837362ee72db785829e0ae6ef3eedf6301def0855a3164bb1dc06bfe4e` / `e610552dba7a1c83d38ff2983199d48f431fa902ce6456c48fee713dbf80f6f4` / `98591fdc77103c17d8133c05a7771fdddb344d5d3a3b8aa20f3da777b8e8c24e` / `bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579` |
| Прежний backup MD / JSON | `bd6debac14dbd0a6443dd81996de7a741b2c2070ded5a368ad8d2419ef4a5058` / `21fb1cc01d5658e4c20991f712e1eb122f5e74cc6399201638b3123e6ce69380` |
