# ThinkCentre · P1 · Обновление R2 до R5 и возврат к R2 в изолированной VM (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM (внутри — дочерняя машина `systemd-nspawn`) стендовый
сценарий `test_release_archive_install_upgrade_and_restore` прошёл **1/1** за **1 228,28 с**:
R2 обновлён до **R5** `d2024c2c…` и возвращён к R2 **двумя способами** (`RESTORE` и
`LOCAL_RESTORE`). На всех **16 фазах** подтверждены 636 файлов, 10 юнитов, 96 HTTP-ответов,
`RELEASE_STATUS_COUNTS=MATCH`, отпечаток Qt и `status.py`; **11 отклонённых неполных
поставок** сохранили R2. `TARGET` — **119/119** (109 прежних + 10 новых), `ARCHIVE_QT` —
**53/53**, `STAMPS=PASS` (**baseline `0ca812dfc4852181` → R5 `ab5114b533b5b968`**, отличен от
R3 `9943a97600b3efca` и R4 `8a10ed936a9ecde5`), `CONTROL` — 4/4 ожидаемых отказа на R4,
`SWITCH` — 4/4, `SWITCH_X11` — 4/4, `SWITCH_CHECK=PASS`. `AUDIT=PASS PHASES=16 REJECTED=11
HTTP=96 FILE_HASHES=320 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16
POOL_REPLIES=16 ARCHIVE_QT=53 MOBILE_GROUP=16 SUBSCRIPTION_PICKER=16 SIDEBAR_BASE=14
SIDEBAR_UPGRADE=2 STATUS_COUNTS=16`. `CLEANUP` — PASS до и после, `SHUTDOWN=PASS`
(`QEMU_RC=0`, образ-основа не изменён, `boot_id` сохранён, пространств имён нет).
Рабочий шлюз не затрагивался: `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
Установка R5 на рабочий шлюз требует отдельного согласования владельца.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r5-rollback-2026-12-30-63330a0b` |
| task_sha / task_sha256 | `98ce023d9c8619ba5a1c5663b1420edaa14a2850` / `5f8d66587b98e16331222328db50cd95b8c9f3e69650ecb924fbb7f282931d63` |
| candidate / candidate_sha | `63330a0b4baa4cc22de64bd60e3319e4f3c220f6` / `63330a0b4baa4cc22de64bd60e3319e4f3c220f6` |
| parent | `5823730c3e242799343a09dde2ca24706f88320b` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-rollback-20261230` / `d18d87b3c7eacc314e3142a5ba04839348a62ee6acf49311658f3a34525fb609` |
| candidate_tar / parent_tar | `8cdc0d2f4c5bf0cb196e6823799cf793c821462201509844958f45bcf3fb418e` / `3d001a677a07b1ab739b929450f1cab455019aa8be9ee817c0c26abef4c28824` |
| files / delta / delta4 / names / qt | `7059530b…` / `eee1e64b…` / `a7019aef…` / `5c363e68…` / `ca19f63c…` |
| prior_report_sha / MD / JSON | `67477abbeb553bc166d58e08dad152ed45578ed8` / `c97c83f1c4dd0f8a69893ad6fb7d9e01d91b2d6eb62080b26aa46e3a934337b7` / `06328cd05a13625be89b76befc96aae99a14aaadb50ac7bf5341e49c2b813e7b` |
| R2 / R5 / R5 sidecar | `2adffdd9…` (2 231 692 Б) / `d2024c2c…` (2 233 002 Б) / `6cb70bbf…` |
| R4 / R4 sidecar | `d26f2038…` (2 232 428 Б) / `cc11330e…` |
| sidebar R2 / R4 / R5 | `0fa5c5ca…` / `9714079c…` / `a835b2d5…` |
| driver / tests / probe | `83f3b320…` / `218c91d2…` / `078e142e…` |
| Время | `started_at_utc=2026-12-30T21:12:30Z`, prep VM `21:16:02–21:26:01Z` (613 с), test VM `21:26:08–21:55:47Z` (1 779 с), гость `21:28:19–21:55:34Z`, `finished_at_utc=2026-12-30T21:57:37Z` |

## Привязка, входы, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `63330a0b…`; от цели
  `0←106`, от R2-основы `cf36f302…` — `0←46`. Кандидат меняет
  `docs/helpers/release_web_rollback.py` (`83f3b320…`) и
  `tests/test_release_subscription_rollback.py` (`218c91d2…`); проба `078e142e…`, dashboard
  `326c07a3…`, префикс `abe6c420…`; `delta` — 7 файлов R2→R5, `delta4` — 1 файл R4→R5,
  `names` — 39, `qt` — 6; бандл, архивы и прежний отчёт `67477abb…` сверены.
- **INPUTS=PASS (14):** `baseline.tar.gz` (R2) `2adffdd9…`, `upgrade.tar.gz` (R5)
  `d2024c2c…`, `upgrade.sha256` `6cb70bbf…`, `reference.tar.gz` (R4) `d26f2038…`,
  `reference.sha256` `cc11330e…`, `candidate.tar` `8cdc0d2f…`, `delta`, `delta4`, `names`,
  `unit-qt-environment.txt` `cac36309…`, `xray` `e87bce58…`, `sing-box` `82b7f19e…`,
  `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…`; `sources.sha256` (14 строк)
  `c6468b1f9173ea94dd4a2e01965f8d8f08424ae726008d52f1975b7fed29367c`.
- **ENVIRONMENT=PASS:** образ-основа Qt `56c6af44…` не изменён; подготовительный одноразовый
  сеанс установил 16 пакетов стенда (`systemd-container`, `network-manager`, `iproute2`,
  `nftables`, `ufw`, `dnsmasq-base`, `sstp-client`, `curl`, `dnsutils`, `openssl`,
  `liblua5.4-0`, `libnetfilter-queue1`, `libnfnetlink0`, `libmnl0`, `zlib1g`, `ripgrep`) и
  штатно выключился (`PREP_QEMU_RC=0`, 613 с). Испытуемый прогон выполнен на его оверлее
  **без сети** (`-nic none`, только `lo`, input только для чтения). Манифест окружения
  **`b24d6f102cef82cb86a49e6fdf42c9b50d1c8b07fd5fb54936d09d240c9a890e`** (39 247 Б) совпал
  с эталоном R3; отличий от запечатанного Qt-манифеста — **+30 / −18** строк.
  **Локальное замечание:** сохранённого готового оверлея стенда на диске не оказалось,
  поэтому он воссоздан отдельным подготовительным сеансом из штатных репозиториев Ubuntu
  (как в стенде R3); тестовый прогон сети не имел, окружение совпало с эталоном побайтно.
- **TARGET=PASS 119/119** (17,06 с): 109 прежних сценариев R4 (cleanup 6, shutdown 4,
  mobile 10, panel snapshot 23, pool replies 18, selective 10, status rollback 6,
  subscription rollback 12, web rollback 20) + **10 новых** в
  `tests/test_release_subscription_rollback.py`: `pinned-`, `wrong_base-baseline_sidebar`,
  `numbered_only-upgrade_sidebar`, `same_sidebar-sidebar_inputs`,
  `no_picker-sidebar_inputs`, `fresh_old-FRESH_SIDEBAR`, `upgrade_old-UPGRADE_SIDEBAR`,
  `restore_new-RESTORE_SIDEBAR`, `local_new-LOCAL_RESTORE_SIDEBAR`,
  `rejection_new-REJECTED_SIDEBAR_SIDEBAR`. Прежние проверки пары хешей, чужих R2,
  подмены R5→R4, совпадения двух хешей и отсутствия режима подписок сохранены.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=7` (R2→R5);
  **DELTA_R4=PASS:** `MEMBERS=766 CHANGED=1` (R4→R5); **SIDEBARS=PASS R2 R4 R5**.
- **ARCHIVE_QT=PASS 53/53** (6,90 с): тесты из архива R5; импорты `xgw.gui.listing`,
  `xgw.gui.pages`, `vpn_ui.xgw.catalog` подтверждены из распакованного payload
  (`ARCHIVE_IMPORTS=PASS`), без подмены из checkout.

## STAMPS и временные установки кнопки

- **STAMPS=PASS:** для R2 и R5 `MANIFEST=MATCH FILES=636`; `baseline=0ca812dfc4852181`,
  payload R5 = **`ab5114b533b5b968`**; он отличен от R3 `9943a97600b3efca` и R4
  `8a10ed936a9ecde5`.
- **CONTROL (R4, offscreen):** 4 сценария, **4 ожидаемых отказа** `missing second
  subscription button`, RC=1; sidebar установки `9714079c…`; `IMPORTS=PREFIX`.
- **SWITCH (R5, offscreen):** 4/4 PASS, RC=0; **SWITCH_X11 (R5, xcb/Xvfb):** 4/4 PASS,
  RC=0; sidebar `a835b2d5…`; оба режима переключают вторую подпись мышью и пробелом при
  нуле ответов, перестановка/удаление ручного источника и длинное имя проходят; 0 POST.
  Идентификаторы сценариев во всех трёх фазах совпали (4 ключа), временные установки
  сохранены (`SWITCH_CHECK=PASS`).

## SYSTEM = PASS (1/1; 16 фаз, 11 отказов, 636 файлов, 10 юнитов, 96 HTTP)

| Фаза | status.py SHA-256 | Qt-отпечаток | Picker | sidebar.py SHA-256 | Status counts |
| --- | --- | --- | --- | --- | --- |
| `FRESH` | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` | `ab5114b533b5b968` | `NUMBERED` | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` | `MATCH` |
| `PREVIOUS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_PANEL_CSS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_PANEL_JS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_ZAPRET2_HTML` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_ZAPRET2_CSS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_ZAPRET2_JS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_SIDEBAR` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_GUI_CATALOG` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_GUI_MAP` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_GUI_WINDOW` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `REJECTED_GUI_LOCATIONS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `UPGRADE` | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` | `ab5114b533b5b968` | `NUMBERED` | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` | `MATCH` |
| `RESTORE` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |
| `LOCAL_RESTORE` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0ca812dfc4852181` | `LEGACY` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `MATCH` |

- **Последовательность Picker (16):** `FRESH=NUMBERED`, `PREVIOUS=LEGACY`, `REJECTED=LEGACY`,
  `REJECTED_PANEL_CSS=LEGACY`, `REJECTED_PANEL_JS=LEGACY`, `REJECTED_ZAPRET2_HTML=LEGACY`,
  `REJECTED_ZAPRET2_CSS=LEGACY`, `REJECTED_ZAPRET2_JS=LEGACY`, `REJECTED_SIDEBAR=LEGACY`,
  `REJECTED_GUI_CATALOG=LEGACY`, `REJECTED_GUI_MAP=LEGACY`, `REJECTED_GUI_WINDOW=LEGACY`,
  `REJECTED_GUI_LOCATIONS=LEGACY`, `UPGRADE=NUMBERED`, `RESTORE=LEGACY`,
  `LOCAL_RESTORE=LEGACY`. `NUMBERED` только на `FRESH` и `UPGRADE`, `LEGACY` на 14 остальных,
  включая 11 отказов и оба возврата.
- **RELEASE_SIDEBAR:** `SIDEBAR_BASE=14` (R2 `0fa5c5ca…`), `SIDEBAR_UPGRADE=2` (R5
  `a835b2d5…`): R5 только на `FRESH` и `UPGRADE`, R2 на 14 остальных фазах; полные хеши —
  в таблице выше.
- **Отпечаток Qt:** `ab5114b533b5b968` на `FRESH`/`UPGRADE`, `0ca812dfc4852181` на 14
  фазах R2; `status.py` — R5 `85b7aa26…` на `FRESH`/`UPGRADE`, R2 `3bff8ae6…` на 14 фазах.
- **11 отклонённых неполных поставок:** `REJECTED`, `REJECTED_PANEL_CSS`,
  `REJECTED_PANEL_JS`, `REJECTED_ZAPRET2_HTML`, `REJECTED_ZAPRET2_CSS`,
  `REJECTED_ZAPRET2_JS`, `REJECTED_SIDEBAR`, `REJECTED_GUI_CATALOG`, `REJECTED_GUI_MAP`,
  `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`; на каждой R2 цел (status/stamp/sidebar
  R2, `RELEASE_UNITS_REJECTED_UNCHANGED`, счётчики `MATCH`).
- **10 юнитов/маркеров:** `RELEASE_UNITS_LOCAL_MODEL_OK`, `RELEASE_UNITS_BACKUP_OK`,
  `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`,
  `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK`, `RELEASE_FRESH_OK`,
  `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`; дополнительно
  `RELEASE_REMOVAL_OK`. `RELEASE_FILES` — `MATCH=636 BUNDLE=MATCH DB=OK` на `FRESH`,
  `PREVIOUS`, `REJECTED`, `UPGRADE`, `RESTORE`, `LOCAL_RESTORE` (целостность настроек и
  `quick_check` `DB=OK`); `RELEASE_PANEL_SNAPSHOT` — `META=EMPTY PIN=EMPTY EVENTS=OK` на
  `FRESH`, `PRESERVED` на остальных; тестовый LAN и sing-box — `RELEASE_LAN_SINGBOX_OK`;
  удаление состояния стенда — `RELEASE_REMOVAL_OK`.
- **Идентификаторы A и B (синтетическое состояние):** в `TARGET` проверены
  `test_two_configured_sources_in_checkout`, `test_reject_foreign_catalog` и 20 сценариев
  `test_subscription_release_trace[...]`, включая `wrong_base-baseline_sidebar`,
  `numbered_only-upgrade_sidebar`, `same_sidebar-sidebar_inputs`, `no_picker-sidebar_inputs`,
  `fresh_old`, `upgrade_old`, `restore_new`, `local_new`, `rejection_new`; синтетические A/B
  различаются по `sidebar.py`/picker-режиму, ложные и подменённые журналы отклоняются.
- **AUDIT=PASS:** `PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=320 PANEL_STATE=16 EMPTY=1
  PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53 MOBILE_GROUP=16
  SUBSCRIPTION_PICKER=16 SIDEBAR_BASE=14 SIDEBAR_UPGRADE=2 STATUS_COUNTS=16`;
  `NEXT_DAY=0` — граница UTC не потребовала смены суток.

## CLEANUP, SHUTDOWN и границы

- **CLEANUP=PASS:** до `{"initial": [], "remaining": [], "state": "PASS"}` (0,48 с), после
  `{"initial": [], "remaining": [], "state": "PASS"}` (0,17 с); каталог стенда удалён;
  `boot_id` не изменился; `ip netns list` до и после пуст; `CLEANUP_FINAL RC=0`.
- **Гость штатно выключен:** `QEMU_RC=0` (`ELAPSED_S=1779`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` без ошибок; образ-основа
  `56c6af44…` не изменён. `R5RB_INNER_RC=0`, `R5RB_END_UTC=21:55:34Z`.
- **Границы:** только одноразовая офлайн-VM; внутри гостя `sudo -n` использовался только для
  `systemd-nspawn`/очистки стенда; рабочий шлюз, его конфигурация, БД, журналы и службы не
  затрагивались; сырые XML/логи/пути не публикуются. Установка R5 на рабочий шлюз требует
  отдельного согласования владельца.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `ENVIRONMENT=PASS`, `TARGET=PASS` 119/119,
`DELTA_R2=PASS` (766/7), `DELTA_R4=PASS` (766/1), `SIDEBARS=PASS`, `STAMPS=PASS`
(`0ca812df…` → `ab5114b5…`), `ARCHIVE_QT=PASS` 53/53, `CONTROL=PASS` 4/4 ожидаемых отказа,
`SWITCH=PASS` 4/4, `SWITCH_X11=PASS` 4/4, `SWITCH_CHECK=PASS`, `SYSTEM=PASS` 1/1
(16 фаз, 11 отказов, 636 файлов, 10 юнитов, 96 HTTP, 320 хешей), `STATUS_COUNTS=PASS` 16/16,
`SUBSCRIPTION_PICKER=PASS` 16/16, `AUDIT=PASS`, `CLEANUP=PASS`, `SHUTDOWN=PASS`,
**`OVERALL=PASS`**. Обновление R2→R5 и оба возврата к R2 в изолированной VM подтверждены;
рабочий шлюз остался на R2 без изменений.

## Входы и ключевые хеши (полные)

| Файл | SHA-256 |
| --- | --- |
| `input/baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `input/candidate.tar` | `8cdc0d2f4c5bf0cb196e6823799cf793c821462201509844958f45bcf3fb418e` |
| `input/delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `input/delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `input/geoip.dat` | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |
| `input/geosite.dat` | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| `input/names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `input/reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `input/reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| `input/sing-box` | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |
| `input/sources.sha256` | `c6468b1f9173ea94dd4a2e01965f8d8f08424ae726008d52f1975b7fed29367c` |
| `input/unit-qt-environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `input/upgrade.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `input/upgrade.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `input/xray` | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |

## Артефакты гостя (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `ARCHIVE_QT.log` | `8cdcbeca04d21703815721c77a893395e694491be18b5e56a9eabeaa9c816043` |
| `ARCHIVE_QT.xml` | `2bfd9a92e805a0dd097696513a0b8a15119f3b60a6a937d7f97f83cedefbaebe` |
| `AUDIT.log` | `5f52edbe1a45e31e58b60cb95c6a098166c56a8e5b908170b999aafba44b51c5` |
| `CLEANUP-AFTER.json` | `4c33ed63854f37da92b8d46f4d7b701519ade54e5cecbd03227a76318e1c38a6` |
| `CLEANUP-BEFORE.json` | `820b8a5baf8f6b6b9d16db5c72ba9841aee1346de148f469dc05703c816da812` |
| `CONTROL.log` | `d616f7b23b74acf2e3f2bbae8ba3f3c04a6b30b36711e1ece595e1b949ba04e3` |
| `CONTROL.xml` | `830be8093a9f59338ec49b7683186d8c75d8dd8acf1b38ff7b984e712bec6e75` |
| `DELTA-R2-R5.log` | `c596dc4f95710a34741890f009c4d1800c18bd9aaffab7331678536176076c9d` |
| `DELTA-R4-R5.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `PACKAGES.log` | `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `SIDEBARS.log` | `92ecc608c73fa9f0ff79e721ce592eb1a8e4346eaceb1ac2ab46d2b7cbe97072` |
| `STAMPS.log` | `78ad91f6f7c060ad4e02d1da2f0a15e034da7da3453c63aa0a5832ada99a7ed5` |
| `SWITCH-CHECK.log` | `27ff80b0233f4fde38493c0b392568e17ea31fb93ff9a62a5cc8b31687b8a06e` |
| `SWITCH-rc.log` | `b7ae6c7824439bd596f4eb0c9f870c144448aa1d991092e9a9d0947d2cea2198` |
| `SWITCH.log` | `8ab6e88ed54b359bfa7406575d74793d1c4983355fdb7c0bf9519a41de7b954a` |
| `SWITCH.xml` | `7140db9bf35a2768e6d94d44697395ca6745c2be4c27df544ea1b16fc9ada659` |
| `SWITCH_X11.log` | `df7d8cb88a36dd581e3f711adb82145b036d2d1106d6f25af82f2f07ecde207f` |
| `SWITCH_X11.xml` | `c621ead053484001a0fdd37936868a32c5bd9f26cc03fbb107c4766989789de3` |
| `SYSTEM.log` | `4f49d45aea21fd2a5987378e093478fc28812cbca048af12d54cd93b8d4b3243` |
| `SYSTEM.xml` | `02c595f4d07ab1a46b23002a023c4c8ea64a5f9bf67ef31c890ba620596fd524` |
| `TARGET.log` | `74d01ecac8a235ceb73fdfff5f62b572a6f2912f6a976f616a14a1423dc6a2dd` |
| `TARGET.xml` | `5324b2a3920274749276e967f95d0d86df6acc2a7a252d41401216af5479bcda` |
| `boot-id` | `ea12d7e31c19b90e7f1607bf231892af6564addb34173e5d694b5fac2c357e01` |
| `environment.txt` | `b24d6f102cef82cb86a49e6fdf42c9b50d1c8b07fd5fb54936d09d240c9a890e` |
| `rc.log` | `9573e99183e938da2d36738dc37c5a77c3feff16e10e5f3db7d3b1b6534bea34` |
| `reference-stage.log` | `9946d163640e6dfce22475064db419a00f095f0d58f6d1c286417b605d789787` |
| `upgrade-stage.log` | `c4f8389a246253415b258e5fc01d23e5d82d4e1e67174abafd79c4de517b7df6` |

## Журналы хоста (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `host/A.log` | `7aa457a0875df335ae50b5886d89a17b1982e55927f45dfe5faad4d892c8d21c` |
| `host/B.log` | `49847a41d7005a06d9e860b14de520f59075b3ab8e8ba6edaeba9725f39b3609` |
| `host/IMAGE-CHECK.log` | `4449b12582f823d913d0ef809f62a006fa680b2ad36ea5bf4072e8addebb8956` |
| `host/SHUTDOWN.json` | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `host/guest-inner.sh` | `3228e0631bb5891192ad845085a7b03778af10699ce3af620ecff3cad3124ae1` |
| `host/guest-root.sh` | `7206a9440771e4d7b4754c56a3d89eae44e232f79dace4e7b9f2a0870f940277` |
| `host/prep-ended-utc.txt` | `644dacd95989ab71eae33215e84d92024dc9ad8ba590798f6402e966c9615d50` |
| `host/prep-host.log` | `d796cad206a90bb02b7b0712177825e62cee532cb78397744ab0727a96f067ca` |
| `host/prep-inner.sh` | `9954c6c30bfcc01d75d7f4edc83b27607c47ad73593d623af270bfde67d12609` |
| `host/prep-qemu.err` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `host/prep-qemu.out` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `host/prep-root.sh` | `5e184e7b7c4b06b4cf289efca21df3a9d68000eee744cad589f07271a65a6e6b` |
| `host/prep-serial.log` | `0ff747f6067f2c296555b6b7b98015dc7fd101c78e0d28b158ea275db2756a25` |
| `host/prep-started-utc.txt` | `4ff40fac18a1aa9161170bd1322a427c85e0d3c5ea9225de974704973bd44276` |
| `host/prep_qemu_rc.txt` | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
| `host/rdump.log` | `682817ca0cf83e0eab32780e525def3e1561a7e64950d53c4a5d5bbea457614e` |
| `host/test-ended-utc.txt` | `a64d87cf494dfae7b76f07a9a7b3be090286e0aa9cf61ce268f2ebfd016b1f1f` |
| `host/test-host.log` | `b72a55e8a087b7d7ae65cc9b01b11976e994a47b4a46f66dce9f6e791a69b0bf` |
| `host/test-qemu.err` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `host/test-qemu.out` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `host/test-serial.log` | `488166af26e23de0ae1b8a007bfca7e302d1da94a8f1f56316999936f79ebcae` |
| `host/test-started-utc.txt` | `6e6fac360d10037ba3a0b679d9e3de1d434472e21018f97ff67033a83a42b6dd` |
| `host/test_qemu_rc.txt` | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
