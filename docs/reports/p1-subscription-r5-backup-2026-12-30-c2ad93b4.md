# ThinkCentre · P1 · Копия для возврата к R2 после строгой проверки R5 (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM пройдены **602/602** контракта (586 прежних + 16
новых): `TARGET 602/602` за 59,37 с, `CLI_REGRESSION=PASS`, `PRIOR_XML=PASS 586/586`.
**16 новых сценариев копирования:** 1 успешное изменение порядка трёх участников,
**9 отклонений до чтения снимка** и **6 отказов на границе копирования** — точные причины
ниже. Проверено, что **вызов R2 по умолчанию требует пять участников**: на трёх участниках
без явного размера он отклоняется `XGW_MEMBERS_CHANGED`; с явным `expected_members=3`
работает. На временной копии R2 подтверждены **636 файлов, 10 юнитов, комплект 1.0.9**;
синтетическое окно — **31 чтение, 300 с, 3 участника, 58 запасных**; перестановка участников
допустима, замена при том же количестве отклоняется `XGW_MEMBERS_CHANGED`. Архивы:
`DELTA_R2` 766/7, `DELTA_R4` 766/1, `PAIR_LAYOUT` 636/629/7/1, `R4_AS_R5=REJECTED`,
`STAGED_LAYOUT` 636/635/636. `ENVIRONMENT=PASS`, `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа
`56c6af44…` не изменён; рабочий шлюз не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r5-backup-2026-12-30-c2ad93b4` |
| task_sha / task_sha256 | `1d71e3e6a21483c01136b27a0d57a9cc30204ec9` / `e2af112a46a0c70484dff44ea513766a7b850b93bdc85054e9aafaabbd0fbc13` |
| candidate / candidate_sha | `c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a` / `c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a` |
| parent | `9ba0abea33a1797769f4beb09840fb03ce104977` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-backup-20261230` / `e610552dba7a1c83d38ff2983199d48f431fa902ce6456c48fee713dbf80f6f4` |
| candidate_tar / parent_tar / files | `8aee450b…` / `56d249e0…` / `cb7cd2be…` |
| backup_helper / backup_tests | `ba5558ee…` / `5ea8fef7…` |
| helper / window_tests / tests | `7353560a…` / `e1d82b96…` / `396ca080…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior window report (MD/JSON) | `5f5015952492b3197302eedbaf672ca4dc47ef5a` / `7d41d5eb…` / `71551324…` |
| prior contracts XML (586) | `d8e3528dc30fda0edb27bd05875918521ad6307690cf4923f2c44b7c81a57b08` |
| R2 / R4 / R5 архивы | `2adffdd9…` / `d26f2038…` / `d2024c2c…` |
| R4 / R5 sidecar | `cc11330e…1599` / `6cb70bbf…` |
| sidebar R2 / R4 / R5 | `0fa5c5ca…` / `9714079c…` / `a835b2d5…` |
| Время | `started_at_utc=2026-12-31T02:12:30Z`, VM `02:14:12–02:18:44Z` (272 с), гость `02:16:27–02:18:31Z`, `finished_at_utc=2026-12-31T02:20:47Z` |

## Привязка, входы, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** цель — `30bff0ad…`; кандидат — `c2ad93b4…`; от цели
  `0←125`, от R2-основы `cf36f302…` — `0←65`; родитель — `0←124` / `0←64`. Изменены только
  `docs/helpers/release_backup_window.py` (`ba5558ee…`) и
  `tests/test_release_backup_window.py` (`5ea8fef7…`); код поставки совпадает с R5;
  `delta` — 7 файлов R2→R5, `delta4` — только sidebar, `names` — 39, `files` — 2; бандл и
  прежние отчёты сверены. **Локальная поправка:** в блоке A карточки отсутствовал экспорт
  бандла из Git (`git show $task:$bundle > $pin/code.bundle`); локально добавлен с проверкой
  SHA-256 `e610552d…` до `git bundle verify`; пины и содержимое не менялись.
- **INPUTS=PASS (11):** `baseline.tar.gz` `2adffdd9…`, `candidate.tar.gz` `d2024c2c…`,
  `candidate.sha256` `6cb70bbf…`, `reference.tar.gz` `d26f2038…`, `reference.sha256`
  `cc11330e…1599`, `candidate.tar` `8aee450b…`, `delta`, `delta4`, `names`, `prior.xml`
  `d8e3528d…` (586); `sources.sha256` (10 строк + сам файл = 11 входов)
  `96bbefa32d89a3e4b5e96aecde53b8b358dbf95f0581149d78345816fe005c18`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` без дополнительных пакетов; манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` собирается и
  проверяется в C до pytest (как и требовала карточка); `-nic none`, только `lo`, вход только
  для чтения, новый instance-id.

## CONTRACTS 602/602 и 16 сценариев копирования

| Группа | Случаев |
| --- | --- |
| `test_release_health_watch` | 214 |
| `test_release_stable_health` | 102 |
| `test_release_measured_health` | 38 |
| `test_release_systemd_recheck` | 18 |
| `test_release_archive_window_readiness` | 53 |
| `test_rotation_journal` | 43 |
| `test_release_window_archives` | 75 |
| `test_release_backup_window` | 34 |
| `test_rotation` | 21 |
| `test_daemon` | 4 |
| **Всего** | **602** |

- **TARGET 602/602** (59,37 с), `CONTRACTS RC=0`; `CLI_REGRESSION=PASS`; 18 R4, 24 R5,
  10 window, 21 мобильный; **PRIOR_XML=PASS 586/586** — прежние ключи равны новому набору
  без 16 handoff-случаев; 10 сценариев окна входят в прежние 586.
- **16 новых (`BACKUP_HANDOFF=PASS`):**

| Группа | Случай | Причина/итог | Пояснение |
| --- | --- | --- | --- |
| `reordered` | `[3]` | `разрешено` | Порядок трёх участников изменён; сборка/настройки не изменились; R2-вызов без strict на 3 участниках отклонён XGW_MEMBERS_CHANGED (по умолчанию R2 требует 5) |
| `gate` | `wrong_pair` | `R5_BACKUP_ARCHIVE_MISMATCH` | В паре указан R4-архив вместо R5 |
| `gate` | `blocked` | `R5_BACKUP_WINDOW_UNCONFIRMED` | В blocked_by присутствует блокировка (MOBILE_REGISTERED_UNITS_MISMATCH) |
| `gate` | `unstable` | `R5_BACKUP_WINDOW_UNCONFIRMED` | health_window.stable=false |
| `gate` | `short` | `R5_BACKUP_WINDOW_UNCONFIRMED` | measurement_span_s=299 < 300 |
| `gate` | `stale` | `R5_BACKUP_WINDOW_UNCONFIRMED` | snapshot_time_state=expired |
| `gate` | `missing` | `R5_BACKUP_WINDOW_UNCONFIRMED` | Отсутствует window_check |
| `gate` | `incomplete` | `R5_BACKUP_WINDOW_UNCONFIRMED` | В window_check.missing_checks добавлен desktop_entrypoints |
| `gate` | `unmeasured` | `R5_BACKUP_MEMBERS_UNCONFIRMED` | alive=2, unmeasured=1 |
| `gate` | `empty` | `R5_BACKUP_MEMBERS_UNCONFIRMED` | alive=0 |
| `drift` | `count` | `XGW_MEMBERS_CHANGED` | alive=2 после якоря |
| `drift` | `replacement` | `XGW_MEMBERS_CHANGED` | Заменён fingerprint одного участника при том же количестве 3 |
| `drift` | `build` | `XGW_ASSEMBLY_CHANGED_DURING_BACKUP` | assembly.builds увеличился после якоря |
| `drift` | `settings` | `XGW_SETTINGS_CHANGED` | Изменён etc/xgw/panel.json |
| `drift` | `daemon` | `SYSTEMD_DAEMON_CHANGED_DURING_BACKUP` | Изменился идентификатор процесса systemd |
| `drift` | `gap` | `XGW_BACKUP_OBSERVATION_GAP` | Пропуск в наблюдениях |

- **Проверка R2 по умолчанию:** `read()` без строгого результата на трёх участниках
  отклоняется `XGW_MEMBERS_CHANGED` (R2 по умолчанию требует 5); с явным
  `expected_members=3` чтение успешно; значения `0`, `True`, `3` как неверный размер
  отклоняются. Перестановка трёх участников допустима и не меняет сборку/настройки; замена
  fingerprint при том же количестве 3 отклоняется `XGW_MEMBERS_CHANGED`.

## Копия на временном дереве R2 (D)

- **SYNTHETIC_WINDOW=PASS:** `READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10`;
  `window_check=CHECKS_PASSED`, `blocked_by` пуст, 10 юнитов, `systemd.confirmed=5`,
  `desktop_entrypoints` оба `MATCH`, `release_bundle.target=MATCH`; приватные идентификаторы
  в JSON не попали.
- **COPY_BOUNDARIES=PASS:** копия R2 — 636 файлов, 10 юнитов, комплект `MATCH`, настройки
  совпадают с открытием; **REORDER=PASS** — обратный порядок участников, `builds=10`,
  настройки не изменились.
- **SAME_COUNT_REPLACEMENT=REJECTED:** замена одного участника при количестве 3 —
  `XGW_MEMBERS_CHANGED`.
- **Архивы:** `DELTA_R2` 766/7; `DELTA_R4` 766/1; `PAIR_LAYOUT` 636/629/7/1;
  `R4_AS_R5=REJECTED`; `STAGED_LAYOUT` 636/635/636 (R2 → один R5-sidebar → возврат).

## SHUTDOWN и границы

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=272`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5BAK_INNER_RC=0`,
  `R5BAK_END_UTC=02:18:31Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб, nspawn,
  установки или отката на рабочем шлюзе. Рабочий шлюз остаётся на R2:
  `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
  `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
  `update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
  `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не
  публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `ENVIRONMENT=PASS`, `CONTRACTS=PASS`
602/602, `BACKUP_HANDOFF=PASS` 16/16, `PRIOR_XML=PASS` 586/586, `DELTA_R2=PASS` (766/7),
`DELTA_R4=PASS` (766/1), `PAIR_LAYOUT=PASS` (636/629/7/1), `R4_AS_R5=REJECTED`,
`STAGED_LAYOUT=PASS` (636/635/636), `SYNTHETIC_WINDOW=PASS` (31/300/3/58/636/10),
`COPY_BOUNDARIES=PASS`, `SAME_COUNT_REPLACEMENT=REJECTED`, `SHUTDOWN=PASS`,
**`OVERALL=PASS`**. Переход от строгого окна R5 к копии для возврата к R2 подтверждён:
перестановка трёх участников допустима, замена при том же количестве, девять нарушений
условий допуска и шесть дрейфов на границе копирования отклоняются с точными причинами;
R2-вызов по умолчанию по-прежнему требует пять участников. Установка R5 на рабочий шлюз
требует отдельного решения владельца, новой строгой проверки и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `8aee450beb77189d0f9588f1eccd8c23b8d4daa3a9ee96fc457b497d0a6c8b79` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `prior.xml` | `d8e3528dc30fda0edb27bd05875918521ad6307690cf4923f2c44b7c81a57b08` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## Выходы VM (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `DELTA-R2-R5.log` | `c596dc4f95710a34741890f009c4d1800c18bd9aaffab7331678536176076c9d` |
| `DELTA-R4-R5.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `SHA256SUMS` | `7a2b5c8d512e56354ef47e7ee73a3f284ec00ed6fffddb7745f68f08f2552afd` |
| `contract-check.log` | `03dd1d588fe7dc57a7724f624021da62030bbd3e3a935c910d70eeaf31d65064` |
| `contracts.log` | `6417ff95323b2dc8c38a2ab7d77adfa38a1ea13d1ae42420b80e3532efe1c5c7` |
| `contracts.xml` | `9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `pair.log` | `1c68f3dc12bfc2bca8f6564e02bfc7ab893257133cf0cdad6b7da3bb6a4ea6ba` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `prior.xml` | `96bbefa32d89a3e4b5e96aecde53b8b358dbf95f0581149d78345816fe005c18` / `d8e3528dc30fda0edb27bd05875918521ad6307690cf4923f2c44b7c81a57b08` |
| `A.log` / `B.log` / `vm-serial.log` | `2ac7ff1730d440dfebb4e7f406dba8b2d5fd56ee8b01073d37578a61d99e897e` / `3b5f8ff4fde284152e9250a40788fa34f37adb792c119a181a9243b3d539f683` / `4684cc0c8c070901a3bb8b267fd84a05c8210a5f50530e8bfffb4ed46997e6bc` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `fbd6ce432889ed49c4e5df2a4946b99ae7ccc5fb1e3738687ccf01d3a2529ac6` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `9b0dfae542fd3e1287e8323c3f8f49a6298913bc37c311559dce9b8fe20b1856` / `6417ff95323b2dc8c38a2ab7d77adfa38a1ea13d1ae42420b80e3532efe1c5c7` / `03dd1d588fe7dc57a7724f624021da62030bbd3e3a935c910d70eeaf31d65064` |
| `pair.log` / `SHA256SUMS` | `1c68f3dc12bfc2bca8f6564e02bfc7ab893257133cf0cdad6b7da3bb6a4ea6ba` / `7a2b5c8d512e56354ef47e7ee73a3f284ec00ed6fffddb7745f68f08f2552afd` |
| `reference.sha256` / R4 архив / R5 sidecar | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038…` / `6cb70bbf…` |
| `release_backup_window.py` / `test_release_backup_window.py` | `ba5558ee0d18c1f43d7dec65baa466c9c18c830af0b4921cdfaf94edf886aa5d` / `5ea8fef795bbfa52a5036193b3cc1567d88fc0eac30145557687ba9ba158277d` |
| `release_archive_window_readiness.py` / `test_release_stable_health.py` / `test_release_window_archives.py` | `7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a` / `e1d82b965792e114ca9e25ea829a108d33911e3f3b363c5172f6b84fe85ee6ce` / `396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6` |
| Прежний window MD / JSON | `7d41d5eb097b9ecbdd0cbe8cdb0034c08658841a53fd0a4702e4bfa7fe8db579` / `715513245a3d6c25eeb427ec2017e35a31782076988eed29ade5e059daeeb3a6` |
