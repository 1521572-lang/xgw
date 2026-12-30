# ThinkCentre · P1 · Обновление R2 до R4 и возврат к R2 в изолированной VM (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM (внутри — дочерний `systemd-nspawn`) стендовый
сценарий `test_release_archive_install_upgrade_and_restore` прошёл **1/1** за 1 193,36 с:
R2 обновлён до **R4** `d26f2038…`, затем возвращён к R2 **двумя способами**
(`RESTORE` и `LOCAL_RESTORE`). На всех **16 фазах** подтверждены 636 файлов установки,
10 юнитов, 96 HTTP-ответов, счётчики панели `MATCH` и отпечаток Qt; `TARGET` 109/109,
`ARCHIVE_QT` 53/53, `STAMPS` PASS (`baseline=0ca812dfc4852181` →
`payload=8a10ed936a9ecde5`, не R3 `9943a97600b3efca`), **11 отклонённых неполных
поставок** с сохранением R2, `CLEANUP` PASS, `AUDIT=PASS` (`PHASES=16 REJECTED=11 HTTP=96
FILE_HASHES=320 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16
POOL_REPLIES=16 ARCHIVE_QT=53 MOBILE_GROUP=16 SUBSCRIPTION_PICKER=16 STATUS_COUNTS=16`).
Окружение стенда совпало с эталоном R3 (`b24d6f10…`, +30/−18 строк к Qt-манифесту),
гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`). Рабочий шлюз не затрагивался:
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `APPLY=SKIPPED`,
`update_started=false`, `install_possible=false`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `HOST_SUDO=SKIPPED`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Установка R4 требует отдельного
согласования владельца.

| Поле | Значение |
| --- | --- |
| job_id | `p1-gui-subscription-rollback-2026-12-29-bd7db509` |
| task_sha / task_sha256 | `25b5372b0ab3b7e41d6dfc47321ca3ce1dc6a9cb` / `478892d23eee9cfd6daa2c46ea66144e4b5b107ed0d9d639b8b3c35f73fecb58` |
| candidate / parent | `bd7db5096bd5e89d73625d618e2bc06cd36da648` / `ac5ce458bd8874253071b2667b869bfea3d17c68` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/gui-subscription-rollback-20261229` / `8d60a4d796096fb4130eb65d7e4391c77dd1585aec9e6172e3266e4d496c22a1` |
| candidate_tar / parent_tar | `54bc7f71b33dcc5d1afce94c2ff0f91b6f2f92eaeca35a5033b37cb77fa35dd3` / `44d0653255481a10235207cbf2bc7f6b7916e6e02d5c547a503b36e77bdea7d2` |
| prior_report_sha / MD / JSON | `99d9505f82e682fe6cce13f351123fb663d3987c` / `e6a842d38e0c6b1962508f2dc9036187564beedc708ad74fa9a11c85267b6adb` / `52f0db1b91fd16184c835c97573df2dacffce529f687108403ea69d09d7900b3` |
| R2 / R4 архив | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` / `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| R4 sidecar / проба | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `078e142e6b7c363cdbb6ab05e883a81b1007360a19dc11ee8a5a37cb93650d5c` |
| Время | `started_at_utc=2026-12-30T00:15:30Z`, test VM `00:27:27–00:53:16Z`, `finished_at_utc=2026-12-30T00:57:16Z` |

## Привязка, входы, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `bd7db509…`; от цели
  `0←106`, от R2-основы `cf36f302…` — `0←46`. Кандидат меняет
  `docs/helpers/release_subscription_probe.py`, `docs/helpers/release_web_rollback.py`,
  `tests/stand/test_machine.py`, `tests/test_release_subscription_rollback.py`; хеш пробы
  `078e142e…`; поставка относительно R2 (`delta`) — 7 файлов, `names` — 39, `qt` — 6;
  бандл, архивы, пины и прежние отчёты сверены.
- **INPUTS=PASS:** 11 входов — `candidate.tar` `54bc7f71…`, `baseline.tar.gz` (R2)
  `2adffdd9…`, `upgrade.tar.gz` (R4) `d26f2038…`, `upgrade.sha256` `cc11330e…`,
  `unit-qt-environment.txt` `cac36309…`, `xray` `e87bce58…`, `sing-box` `82b7f19e…`,
  `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…`, `delta`, `names`;
  `sources.sha256` `400eeda9…`.
- **ENVIRONMENT=PASS:** подготовительный сеанс (как в стенде R3) установил 16 пакетов
  стенда в одноразовый оверлей; испытуемый прогон выполнен на нём без сети (`-nic none`,
  только `lo`). `--prepare-offline-guest` — `OFFLINE_GUEST=PASS`, `PACKAGES=PASS`;
  фактический манифест окружения **`b24d6f102cef82cb86a49e6fdf42c9b50d1c8b07fd5fb54936d09d240c9a890e`**
  (39 247 Б), совпал с эталоном R3; отличий от запечатанного Qt-манифеста — **30
  добавленных и 18 обновлённых строк** (пакеты стенда и зависимости, Python не менялся).
  Образ-основа `56c6af44…`; принятый образ не изменён.

## TARGET, DELTA, STAMPS, ARCHIVE_QT

- **TARGET=PASS 109/109** (13,53 с): прежние 97 случаев стенда + 2 проверки источников
  модулей (`test_foreign_import_root_is_rejected`, `test_foreign_import[package]`,
  `test_foreign_import[desktop]`, `test_foreign_desktop_is_rejected`) + 10 сценариев
  журнала (`test_two_configured_sources_in_checkout`, `test_reject_foreign_catalog`,
  8 `test_subscription_release_trace[...]`: лишний/частичный/отсутствующий вклад picker,
  неверный предыдущий/новый picker, потерянный локальный возврат, отсутствие счётчика,
  неверный хеш `RESTORE_GUI_BACKEND`, устаревшие `UPGRADE_STATUS_COUNTS`).
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=7` (R2→R4).
- **STAMPS=PASS:** `MANIFEST=MATCH FILES=636` для обоих префиксов;
  `baseline=0ca812dfc4852181`, `payload=8a10ed936a9ecde5`; payload отличен от R3
  `9943a97600b3efca`; оба идентификатора 16 hex.
- **ARCHIVE_QT=PASS 53/53** (7,28 с): тесты из архива R4; импорты `xgw.gui.listing`,
  `xgw.gui.pages`, `vpn_ui.xgw.catalog` подтверждены из распакованного payload
  (`ARCHIVE_IMPORTS=PASS`), без подмены из checkout.

## SYSTEM = PASS (1/1; 16 фаз, 11 отказов, 636 файлов, 10 юнитов, 96 HTTP)

`SYSTEM.log`/`SYSTEM.xml`: 1 passed за **1 193,36 с**. Последовательность фаз и значения:

| Фаза | status.py | GUI stamp | Picker | Итог |
| --- | --- | --- | --- | --- |
| `FRESH` (R4) | `85b7aa26…` | `8a10ed936a9ecde5` | `NUMBERED` | R4 установлен; 636/10/96; `MATCH` |
| `PREVIOUS` (R2) | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | R2; `MATCH` |
| `REJECTED` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | неполная поставка отклонена; R2 цел |
| `REJECTED_PANEL_CSS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_PANEL_JS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_ZAPRET2_HTML` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_ZAPRET2_CSS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_ZAPRET2_JS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_SIDEBAR` (GUI) | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_GUI_CATALOG` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_GUI_MAP` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_GUI_WINDOW` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `REJECTED_GUI_LOCATIONS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | отклонено; R2 цел |
| `UPGRADE` (R4) | `85b7aa26…` | `8a10ed936a9ecde5` | `NUMBERED` | R4 установлен; 636/10/96; `MATCH` |
| `RESTORE` (R2) | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | возврат к R2; `MATCH` |
| `LOCAL_RESTORE` (R2) | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | локальный возврат после перезагрузки; `MATCH` |

- **11 отклонённых неполных поставок:** `PANEL`, `PANEL_CSS`, `PANEL_JS`, `ZAPRET2_HTML`,
  `ZAPRET2_CSS`, `ZAPRET2_JS`, `SIDEBAR` (GUI), `GUI_CATALOG`, `GUI_MAP`, `GUI_WINDOW`,
  `GUI_LOCATIONS`; каждая отклонена с сохранением R2 (`RELEASE_UNITS_REJECTED_UNCHANGED`,
  status/stamp не изменились, счётчики `MATCH`).
- **10 юнитов:** маркеры `RELEASE_UNITS_*` — `LOCAL_MODEL_OK`, `BACKUP_OK`,
  `REJECTED_UNCHANGED`, `EFFECTIVE_OK`, `BASELINE_OK`, `LOCAL_RESTORE_OK`; проход через
  тестовый LAN и sing-box — `RELEASE_LAN_SINGBOX_OK`.
- **STATUS_COUNTS=PASS 16/16:** на всех фазах счётчики панели совпали с составом списков,
  `MATCH` (включая R2 — фактическое наблюдение `MATCH`, не `STALE`); `3/58` из прежнего
  синтетического сценария в этом стенде не используется — у стенда свой состав, сравнение
  шло с фактическим составом.
- **SUBSCRIPTION_PICKER=PASS (16):** последовательность выше — `NUMBERED` только на
  `FRESH` и `UPGRADE`, `LEGACY` на остальных 14 фазах, включая 11 отказов и оба возврата.
  Проба на синтетических A/B без сессии панели: при 0 ответов B видна в списке без
  серверов; после свежего ответа у B появляется одна строка; выбор/идентификаторы A и B
  сохраняются; в legacy — без `1/2`, B скрыта. Визуальный выбор и обновление проверены в
  предыдущем задании.
- **AUDIT=PASS:** `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=320 PANEL_STATE=16
  EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53
  MOBILE_GROUP=16 SUBSCRIPTION_PICKER=16 STATUS_COUNTS=16`. `FILE_HASHES=320` — 636 файлов
  установки, 10 юнитов, 96 HTTP-ответов, 16 фаз; `PANEL_STATE=16`, `ROUTE_POLICY=16`,
  `POOL_REPLIES=16`, `MOBILE_GROUP=16`, `SUBSCRIPTION_PICKER=16`, `STATUS_COUNTS=16`.
  Пустой каталог только на `FRESH` (`EMPTY=1`), на остальных 15 — `PRESERVED`; смена
  суток (`NEXT_DAY`) не потребовалась.

## CLEANUP и SHUTDOWN

- **CLEANUP=PASS:** `CLEANUP-BEFORE`: `initial=[] remaining=[] state=PASS` (каталог
  `systemd-nspawn` отсутствует до старта); `CLEANUP-AFTER`: `state=PASS`, `initial=[]`,
  `remaining=[]`; каталог стенда удалён, пространств имён, процессов и временных
  монтирований не осталось; `cleanup_rc=0`, `CLEANUP_FINAL RC=0`. Загрузка гостя
  (идентификатор загрузки гостя) не изменилась.
- **SHUTDOWN=PASS:** `QEMU_RC=0`; гость штатно выключен после `POWEROFF_REQUEST`; контроль
  через `shutdown.py`: `guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`; `qemu-img check` — без ошибок; принятый
  образ не изменён. Временный оверлей и приватные данные не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `ENVIRONMENT=PASS`, `TARGET=PASS` 109/109,
`DELTA_R2=PASS` 766/7, `STAMPS=PASS` (`0ca812dfc4852181` → `8a10ed936a9ecde5`),
`ARCHIVE_QT=PASS` 53/53, `SYSTEM=PASS` 1/1, `STATUS_COUNTS=PASS` 16/16,
`SUBSCRIPTION_PICKER=PASS` 16 (`FRESH`/`UPGRADE` — `NUMBERED`, остальные 14 — `LEGACY`),
`AUDIT=PASS`, `CLEANUP=PASS`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**. R2 обновлён до R4
`d26f2038…` и возвращён к R2 обоими способами; 11 неполных поставок отклонены без порчи
R2. Рабочий шлюз не менялся: `APPLY=SKIPPED`, `update_started=false`,
`install_possible=false`; `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`.
Для установки R4 нужны отдельное согласование владельца, строгий допуск и свежая
проверенная резервная копия. Работа завершена после отчёта.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `400eeda9cb6da3b0b912fdd1b4803f4301ed1c055e3a79d9e79fa84c29dce674` |
| `TARGET.xml` / `TARGET.log` | `0ac090ecac7074e2f6467f657919c64cbdb12954c1c18d290783b08bb915ae8c` / `acc7a075e529587a9d9dde35dd74979fff924f1a5cec8b0cc54097fa8828fe05` |
| `ARCHIVE_QT.xml` / `ARCHIVE_QT.log` | `a5206b4240b573d4820e231c715d81f1fec3089f8ee83ee804192ff2aac836ea` / `d21208cac46cbf143e95b3a9a8e29109844d7442fdcef49eb27485afb2a7173a` |
| `SYSTEM.xml` / `SYSTEM.log` | `70ff29338364d2743bccd4fa92e9198c31c0ad19d63bf8601c6de6122cc99c15` / `10cc4e7704447c083da4a034d4749fa6b196d6f676aaff863a564205f8482728` |
| `STAMPS.log` / `DELTA-R2-R4.log` | `f0151e0aeb8ce32018a087d20d1ce84ae2616a61e70fbc112a1a3c53e8b384dc` / `c596dc4f95710a34741890f009c4d1800c18bd9aaffab7331678536176076c9d` |
| `AUDIT.log` / `rc.log` / `SHA256SUMS` | `e219302df1f3cf2667bfa468c6a3840e5622bc7cde5eee137f90f9c9cc19c266` / `41cf055849da044b9dfe908c41c3985677ebb00af55ad7f55436c33c3aaab715` / `920a43e2c269ad06cf2caa5de3cf0f28227153b40d94bbffc1dfa9b4a3527a8f` |
| `CLEANUP-BEFORE.json` / `CLEANUP-AFTER.json` | `edb1c9ec0ec326c5a686c91059ba03dac39b3ed4da6ad08142d42aa253b18088` / `0bdb1127c18caa317be6b36bfa1eb93c7aceea6b2fc547f6d5681c6ad96074b7` |
| `environment.txt` / `PACKAGES.log` / идентификатор загрузки | `b24d6f102cef82cb86a49e6fdf42c9b50d1c8b07fd5fb54936d09d240c9a890e` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` / `f28152f8437a89b7b0f7986ea63a48343b0349e0ea0e25443c43f159bc044997` |
| `A.log` / `B1.log` | `16343e2e3cbed0d8ba214f7d30ebfe86d0336a14f5acf0ff34a8b7e3e80aea31` / `2484f5c6b4296c6abd1d4f21a05f7b10626c0c929e5e8cd40aea11a89abb5286` |
| серийный журнал VM / prep-журнал | `114decac4466728038d09ce7e291b930810043d075858ea70629af32cd5f7f1b` / `a680c368845ade26b8e28ca788e68d7e1a65850bcb3fca4ec1ab796e3c0a6d2c` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `365797028ce43d84f962eaf515b4661387804481b5cb9a2f8379b9a4ebbff2d8` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
