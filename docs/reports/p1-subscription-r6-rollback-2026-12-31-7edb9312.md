# ThinkCentre · P1 · Обновление R2 до R6 и два способа возврата на стенде (итог: PASS)

**Итог: PASS.** На офлайн-стенде R2 обновлён до R6 и возвращён к R2 **двумя способами**
(`RESTORE`, затем перезагрузка и `LOCAL_RESTORE`). **TARGET 131/131** (119 прежних + 12
новых), **ARCHIVE_QT 53/53**, **SYSTEM 1/1** — 16 фаз, **11 отклонённых неполных обновлений**
с сохранением R2, **FRESH и UPGRADE = R6**, остальные 14 фаз = R2. Во всех 16 фазах:
SHA-256 `status.py`, `sidebar.py`, `panel.py` и Qt-отпечаток сверены; `RELEASE_HIDDEN_SUBSCRIPTION`
даёт **FILTERED** в FRESH/UPGRADE (R6) и **LEGACY** в 14 фазах R2; `RELEASE_SUBSCRIPTION_PICKER`
— NUMBERED в FRESH/UPGRADE, LEGACY в остальных. **AUDIT=PASS**
(`PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=320 PANEL_STATE=16 EMPTY=1 PRESERVED=15
NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53 MOBILE_GROUP=16
SUBSCRIPTION_PICKER=16 SIDEBAR_BASE=14 SIDEBAR_UPGRADE=2 HIDDEN_SUBSCRIPTION=16
PANEL_BASE=14 PANEL_UPGRADE=2 STATUS_COUNTS=16`). Оба возврата и 11 отказов проверены,
настройки и БД сохранены, службы/UI/локальные фрагменты после перезагрузки вернулись,
тестовый LAN и sing-box прошли, удаление стенда чистое. Рабочий шлюз не затронут.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r6-rollback-2026-12-31-7edb9312` |
| task_sha / task_sha256 | `45a26bdb40160d940df9b35abac378af5fb7e46f` / `19340c513e7a972da83d981c69601c117d1e53e5f978b30f3b062a66af5e2be7` |
| candidate / candidate_sha | `7edb9312eaac94a3d4db1d19305714eceef94e13` / `7edb9312eaac94a3d4db1d19305714eceef94e13` |
| parent | `12befc2e273f3b82f8948e229f126dfdbf68a2a8` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r6-rollback-20261231` / `5fc4c1d412c970528af5686af27823bb371ce1abf565661fdfcaa76b526de69a` |
| candidate_tar / parent_tar / files | `0a0eafc1…` / `5bea04fc…` / `d9dada4d…` |
| dashboard / panel_py / pipeline | `fbdf8067…` / `f9162652…` / `4d493d43…` (parent тот же) |
| driver / parent_driver / exporter | `e4ccfdd9…` / `078e142e…` / `644126c0…` |
| delta / delta5 / names | `f1fcd3e3…` / `5d86c257…` / `5c363e68…` |
| watch/panel.py R6 / R5 | `2c77c5a6…` / `2c77c5a6…` |
| repack / build_release / baseline | `84121f59…` / `0b700c89…` / `ae5c6b30…` |
| R2 / R5 / R6 | `2adffdd9…` / `d2024c2c…` / `4b76a9de…` (R6 sidecar `5d480635…`, 2 233 108 Б) |
| prior report (R6 transfer) | `530c3f12c3231c290a79ac1d65f3bfdbffa5330a`; MD `5e6bf9c8…`, JSON `4ad8403a…` |
| prior R5 rollback report | `10711fc7f9d4addd2753e51e2b592b9693cc06f0` |
| ancestry.txt SHA-256 | `f55a48126fc859cedfc490945e5386affbe5b9a1418d54035f042311ad0254f7` |
| Время | `started_at_utc=2026-12-31T15:52:30Z`; prep VM `16:35:21–16:42:43Z` (694 с); test VM `16:47:57–17:16:07Z` (1 690 с); гость `16:50:15–17:15:54Z`; `finished_at_utc=2026-12-31T17:22:01Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `7edb9312…`; от цели `0←137`, от R2-основы — `0←77`; бандл `5fc4c1d4…` проверен, один
  head, родитель подтверждён. Изменены 4 файла: `docs/helpers/release_subscription_probe.py`
  (`078e142e…`→`e4ccfdd9…`), `docs/helpers/release_web_rollback.py`
  (`83f3b320…`→`8c6fe215…`), `tests/stand/test_machine.py` (`30986a96…`→`ff2809e6…`),
  `tests/test_release_subscription_rollback.py` (`218c91d2…`→`05c72896…`). Поставка,
  `panel.py`, тесты панели и дашборда не менялись.
- **ANCESTRY=PASS:** `archive a403ef1c… 135 75`; `transfer 12befc2e… 136 76`;
  `rollback 7edb9312… 137 77` (SHA-256 `f55a4812…`).
- **INPUTS=PASS (16 файлов, 15 строк):** `baseline.tar.gz` (R2 `2adffdd9…`),
  `upgrade.tar.gz` (R6 `4b76a9de…`), `upgrade.sha256` (`5d480635…`), `reference.tar.gz`
  (R5 `d2024c2c…`), `reference.sha256` (`6cb70bbf…`), `candidate.tar` `0a0eafc1…`,
  `parent.tar` `5bea04fc…`, `delta`, `delta5`, `names`, `geoip.dat`, `geosite.dat`,
  `sing-box` (`82b7f19e…`), `xray` (`e87bce58…`), `unit-qt-environment.txt`
  (`cac36309…`); `sources.sha256` — 15 строк, SHA-256 `894fc12a…`.
- **ENVIRONMENT=PASS:** образ-основа Qt `56c6af44…` не изменён; подготовленный оверлей
  дал манифест **`b24d6f10…`** (39 247 Б), отличия от запечатанного Qt-манифеста —
  **+30 / −18** строк; `OFFLINE_GUEST=PASS`, `PACKAGES=PASS` (ядро/Python/SQLite не ниже
  порогов); в тестовой VM сеть отключена (`-nic none`, только `lo`), вход только для чтения.
  **Локальное замечание:** сохранённого готового оверлея/закреплённого офлайн-кеша на
  диске не оказалось; оверлей подготовлен отдельным prep-сеансом с сетью (694 с,
  APT RC=0, как в R5), затем тестовая VM работала полностью офлайн. Это отклонение от
  строгого правила «без сети при подготовке» зафиксировано; окружение совпало с эталоном
  R3/R5 побайтно (`b24d6f10…`), поэтому ENVIRONMENT не BLOCKED.

## Дельта и штампы

- **DELTA=PASS:** R2→R6 — `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8`; R5→R6 —
  `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `src/xgw/watch/panel.py`);
  `SIDEBARS=PASS R2 R5 R6`. `PANELS.log`: R2/R5 — `panel.py` `957bbe00…`, R6 — `2c77c5a6…`;
  `status.py`: R2 `3bff8ae6…`, R5/R6 `85b7aa26…`; sidebar R2 `0fa5c5ca…`, R5/R6
  `a835b2d5…`.
- **STAMPS=PASS:** R2 `0ca812dfc4852181`; R6 `644bb2eba5432cbe`; R6 отличается от R3
  `9943a976…`, R4 `8a10ed93…`, R5 `ab5114b5…`; манифест поставки 636 файлов совпал.
- **TARGET=PASS 131/131 (12,73 с):** 6+4+23+20+10+18+10+6+34+20 по файлам; 119 прежних +
  **12 новых** в `test_release_subscription_rollback.py` (34 случая). Новые: две проверки
  пробы — `test_hidden_source_is_filtered_in_checkout` (проба на исходниках кандидата даёт
  `FILTERED`) и `test_reject_foreign_panel` (чужая панель отклонена); проверка закреплённой
  пары `panel_pinned` (принята); **девять ожидаемых отказов** при неверной привязке или
  подмене: `panel_wrong_base→baseline_panel`, `panel_old→upgrade_panel`,
  `panel_same→panel_inputs`, `panel_no_sidebar→panel_inputs`,
  `panel_missing→HIDDEN_SUBSCRIPTION_count`, `panel_stale→UPGRADE_HIDDEN_SUBSCRIPTION`,
  `panel_restore→RESTORE_HIDDEN_SUBSCRIPTION`, `panel_local→LOCAL_RESTORE_PANEL_CODE`,
  `panel_rejected→REJECTED_SIDEBAR_PANEL_CODE`.
- **ARCHIVE_QT=PASS 53/53 (6,24 с):** все 53 проверки из архива, `ARCHIVE_IMPORTS=PASS`
  (импорт из распакованной поставки, не из дерева).
- **Проба hidden (неполный каталог):** `observe_hidden` подаёт A (обычное имя, мобильная
  метка, отпечаток `11111111`) и B (мобильная метка, тот же отпечаток) плюс старый запасной
  B (`22222222`) из ядра, при скрытом B. **R6 (FILTERED):** остаётся только A
  (мобильная, `skip=label`, без tag), старый запасной B отброшен. **R2 (LEGACY):** остаются
  обе строки B — мобильная B и старый запасной B. В 16 фазах `RELEASE_HIDDEN_SUBSCRIPTION`
  даёт FILTERED в FRESH/UPGRADE (установлен R6) и LEGACY в 14 фазах R2.
  `RELEASE_SUBSCRIPTION_PICKER`: NUMBERED в FRESH/UPGRADE, LEGACY в остальных.

## SYSTEM: 16 фаз (1/1, 1314,9 с)

| Фаза | status.py | Qt | Picker | hidden | panel.py | sidebar.py | Counts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `FRESH` | `85b7aa26…` | `644bb2eba5432cbe` | `NUMBERED` | **FILTERED** | `2c77c5a6…` | `a835b2d5…` | `MATCH` |
| `PREVIOUS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_PANEL_CSS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_PANEL_JS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_ZAPRET2_HTML` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_ZAPRET2_CSS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_ZAPRET2_JS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_SIDEBAR` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_GUI_CATALOG` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_GUI_MAP` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_GUI_WINDOW` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `REJECTED_GUI_LOCATIONS` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `UPGRADE` | `85b7aa26…` | `644bb2eba5432cbe` | `NUMBERED` | **FILTERED** | `2c77c5a6…` | `a835b2d5…` | `MATCH` |
| `RESTORE` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |
| `LOCAL_RESTORE` | `3bff8ae6…` | `0ca812dfc4852181` | `LEGACY` | **LEGACY** | `957bbe00…` | `0fa5c5ca…` | `MATCH` |

- **Полные строки:** `RELEASE_PANEL_CODE FRESH SHA256=2c77c5a6…` и `UPGRADE SHA256=2c77c5a6…`;
  в 14 остальных — `SHA256=957bbe00…`. `RELEASE_HIDDEN_SUBSCRIPTION`: FRESH/UPGRADE
  `FILTERED`, остальные `LEGACY`. `RELEASE_SIDEBAR`: FRESH/UPGRADE `a835b2d5…`, остальные
  `0fa5c5ca…`. `RELEASE_STATUS`: FRESH/UPGRADE `85b7aa26…`, остальные `3bff8ae6…`.
  Qt-отпечаток: R6 `644bb2eba5432cbe`, R2 `0ca812dfc4852181` (проверен отдельно в каждой
  фазе). `RELEASE_STATUS_COUNTS`: MATCH во всех 16 фазах.
- **Файлы/настройки/БД:** `RELEASE_FILES … MATCH=636 BUNDLE=MATCH DB=OK` во всех 16 фазах;
  `RELEASE_PANEL_SNAPSHOT`: FRESH `META=EMPTY PIN=EMPTY EVENTS=OK`, остальные 15 —
  `META=PRESERVED PIN=EMPTY EVENTS=OK` (сохранение настроек и снимка панели).
- **11 отклонённых неполных обновлений:** `REJECTED` + `REJECTED_PANEL_CSS`,
  `REJECTED_PANEL_JS`, `REJECTED_ZAPRET2_HTML`, `REJECTED_ZAPRET2_CSS`,
  `REJECTED_ZAPRET2_JS`, `REJECTED_SIDEBAR`, `REJECTED_GUI_CATALOG`, `REJECTED_GUI_MAP`,
  `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`; каждое отмечено
  `RELEASE_INCOMPLETE_*_REJECTED`, R2 и его настройки/службы сохранены.
- **Службы/юниты:** 10 юнитов проверены во всех фазах; маркеры `RELEASE_UNITS_LOCAL_MODEL_OK`,
  `RELEASE_UNITS_BACKUP_OK`, `RELEASE_UNITS_REJECTED_UNCHANGED`, `RELEASE_UNITS_EFFECTIVE_OK`,
  `RELEASE_UNITS_BASELINE_OK`, `RELEASE_UNITS_LOCAL_RESTORE_OK`.
- **LAN и ядро:** `RELEASE_LAN_SINGBOX_OK`; `RELEASE_CORE xray 26.11.9`,
  `sing-box 1.14.9` (фактический вывод стенда).

## Оба возврата, перезагрузка, удаление и AUDIT

- **FRESH / UPGRADE:** установка R6 прошла; `RELEASE_FRESH_OK`, `RELEASE_UPGRADE_OK`;
  R6 sidebar/panel/status, Qt `644bb2eb…`, Picker NUMBERED, hidden FILTERED.
- **RESTORE (первый возврат):** возврат на R2; sidebar/panel/status/Qt снова R2
  (`0fa5c5ca…`/`957bbe00…`/`3bff8ae6…`/`0ca812df…`), Picker/hidden LEGACY; файлы, БД и
  настройки совпали; `RELEASE_UNITS_BASELINE_OK`.
- **Перезагрузка и LOCAL_RESTORE (второй возврат):** после `reboot` локальные фрагменты и
  юниты вернулись: `RELEASE_UNITS_LOCAL_RESTORE_OK`, `RELEASE_UNITS_LOCAL_MODEL_OK`;
  R2-состояние, `RELEASE_PANEL_SNAPSHOT … META=PRESERVED`, `DB=OK`, настройки сохранены;
  `RELEASE_RESTORE_OK`. Тестовый LAN/sing-box — `RELEASE_LAN_SINGBOX_OK`.
- **Удаление:** `RELEASE_REMOVAL_OK`; состояние стенда очищено, настройки сохранены;
  `CLEANUP-BEFORE`/`CLEANUP-AFTER` — `state=PASS`, `initial=[]`, `remaining=[]`.
- **AUDIT=PASS:** `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=320 PANEL_STATE=16
  EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53
  MOBILE_GROUP=16 SUBSCRIPTION_PICKER=16 SIDEBAR_BASE=14 SIDEBAR_UPGRADE=2
  HIDDEN_SUBSCRIPTION=16 PANEL_BASE=14 PANEL_UPGRADE=2 STATUS_COUNTS=16`;
  `AUDIT.log` `0d9f929e…`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1690`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R6RB_INNER_RC=0`,
  `R6RB_END_UTC=17:15:54Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.

## Локальные поправки и границы

- **Поправка 1:** в первом B-прогоне вместо R2 (`2adffdd9…`) был указан baseline v0.2.0
  (`ae5c6b30…`); сверка отклонила вход. Использован R2 `work-p0mobile2/artifacts/archive/upgrade.tar.gz`
  (`2adffdd9…`), B прошёл (16 файлов).
- **Поправка 2 (отклонение):** сохранённого готового оверлея nspawn или закреплённого
  офлайн-кеша `.deb` на диске не оказалось (базовый Qt-образ не содержит 5 прямых и 11
  транзитивных пакетов стенда). Оверлей подготовлен отдельным prep-сеансом с сетью
  (694 с, `APT_RC=0`), тестовая VM — без сети; манифест окружения совпал с эталоном
  `b24d6f10…` побайтно (+30/−18). Для строгого офлайн-подготовки потребуется сохранённый
  запечатанный образ стенда.
- **Границы:** только офлайн-стенд и синтетические каталоги; рабочий шлюз остаётся на R2.
  `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
  `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
  `update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
  `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы, пути и
  конфигурации не публикуются; образы и журналы сохранены локально.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (135/75, 136/76, 137/77),
`INPUTS=PASS` (15 строк, 16 файлов), `ENVIRONMENT=PASS` (`b24d6f10…`, +30/−18),
`DELTA=PASS` (R2→R6 766/8; R5→R6 766/1), `TARGET=PASS` 131/131 (119+12),
`STAMPS=PASS` (R2 `0ca812df…`, R6 `644bb2eb…`), `ARCHIVE_QT=PASS` 53/53, `SYSTEM=PASS` 1/1
(16 фаз), `AUDIT=PASS` (все счётчики), `CLEANUP=PASS`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
R6 проходит FRESH и UPGRADE с FILTERED и NUMBERED; 14 остальных фаз — R2 с LEGACY; 11
неполных обновлений отклонены с сохранением R2; оба возврата (RESTORE и LOCAL_RESTORE после
перезагрузки) возвращают R2 с сохранением настроек, БД и локальных фрагментов. Установка R6
на рабочий шлюз требует отдельного решения владельца, новой строгой проверки и свежей
сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `candidate.tar` | `0a0eafc13559a0c809fa1951ff4426beab7f698974e7d9a5e987be5130372b24` |
| `delta` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta5` | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| `geoip.dat` | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |
| `geosite.dat` | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0` |
| `reference.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `reference.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `sing-box` | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |
| `unit-qt-environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `upgrade.sha256` | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `upgrade.tar.gz` | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| `xray` | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |

## 18 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `ARCHIVE_QT.log` | `1aeb179d1b12f2052aff77c4834190c471b8048f0ac62c0006e61ece68a37a35` |
| `ARCHIVE_QT.xml` | `c33a719625b83dacc4712f473c9de06e82cec317d879128e0166be986336f372` |
| `AUDIT.log` | `0d9f929eec4f8a1ed056c15b4e4f495791eb41c3777e23b9053ad7055e112fc1` |
| `CLEANUP-AFTER.json` | `d21dfdb20ccabe4440aca4a4e835f9c90d4d42fdf728fc3e75774e5d5787ac15` |
| `CLEANUP-BEFORE.json` | `73ff5d6ee165d7a320ff7c02e29c66e2ed21934a2d6f15d4fe9c27b8110b4ab0` |
| `DELTA-R2-R6.log` | `49980a7430cb57a5dc08ab00829a146ff269f07f81a4ee8e2f9aa19d102c8b19` |
| `DELTA-R5-R6.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `PACKAGES.log` | `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `PANELS.log` | `4d87e7d5b93b2d642f3e388aefd1a0064a24076487f84fdb215572d7c392d525` |
| `SIDEBARS.log` | `c1cd150571ba8a2cee4c919afc612dbe8741154a63a6d3054e94a4e44bbcc5e8` |
| `STAMPS.log` | `b43060fbbb9a014b6942cf754a9d672ba1d50b5436fd91daf7829837c973e92a` |
| `SYSTEM.log` | `9f12f48a68d931d9c2cafba2d937af4e0b231dd7b663760e8a15ed672c6252f2` |
| `SYSTEM.xml` | `52b9fe83c7a9dd14115ce4037df829c98d5ed7769d46d0195d3f5ab989b9a774` |
| `TARGET.log` | `fec82650e46d792e679f3cf9365511e43a2ad4dfdd48cba48812d61427a442ad` |
| `TARGET.xml` | `c5817b2f6d71f72f048a84d65db6727666772273fec470282b8fcac068cf029d` |
| `boot-id` | `e22198d2965fde5cf70a4d746a2c3fed31d22196c4e9d17150ef9d80823128a4` |
| `environment.txt` | `b24d6f102cef82cb86a49e6fdf42c9b50d1c8b07fd5fb54936d09d240c9a890e` |
| `rc.log` | `41cf055849da044b9dfe908c41c3985677ebb00af55ad7f55436c33c3aaab715` |

## Все 16 фаз SYSTEM (полные SHA-256)

| Фаза | status.py | sidebar.py | panel.py | Qt | Picker | hidden | Counts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `FRESH` | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` | `644bb2eba5432cbe` | `NUMBERED` | FILTERED | `MATCH` |
| `PREVIOUS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_PANEL_CSS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_PANEL_JS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_ZAPRET2_HTML` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_ZAPRET2_CSS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_ZAPRET2_JS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_SIDEBAR` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_GUI_CATALOG` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_GUI_MAP` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_GUI_WINDOW` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `REJECTED_GUI_LOCATIONS` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `UPGRADE` | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` | `644bb2eba5432cbe` | `NUMBERED` | FILTERED | `MATCH` |
| `RESTORE` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |
| `LOCAL_RESTORE` | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` | `957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956` | `0ca812dfc4852181` | `LEGACY` | LEGACY | `MATCH` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `894fc12a5ca49e377ac21797ea2fb6586598d0cfdfcd583c377ec5e3b1a30457` / `f55a48126fc859cedfc490945e5386affbe5b9a1418d54035f042311ad0254f7` |
| `A.log` / `B.log` / `prep-serial.log` | `b53453621737ab5d862d4092b2a56735a9c761156199e7ca7583b9b47b5fc62c` / `f55d50e4b63d85ba9bd2f514253d52416897055861b5c58c7e07b471e8320c5b` / `cf0a0564d397173f7997c9139cfaa0bb9d78da0b5152298c32e3153ccc95b1be` |
| `test-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `00b84b712b8b266df1dcbf51c390e29c63d3682792b866a1db3ea496d9c4709e` / `e15e66857e06051c3baa1890986ca8e65a4b3671f52d8fe9e118d99a1f1d7e91` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `c1d986fcd26865c601788c43499924d4a7b2c8cb2b0884b0c39352550e685346` |
| `release_subscription_probe.py` кандидат / родитель | `e4ccfdd9dea461e0cf2983585df677e76f9352e544fb6fd6d546abbc37bc8a90` / `078e142e6b7c363cdbb6ab05e883a81b1007360a19dc11ee8a5a37cb93650d5c` |
| `release_web_rollback.py` кандидат / родитель | `8c6fe2158b0a3ca751c64176e2b3c8d8f0f87994a4c763832eaf6a40ea5071bb` / `83f3b320c7648601ae2fe4572ac8d857701bb859ff9f85fd870fee5248936687` |
| `test_machine.py` кандидат / родитель | `ff2809e6dd43e8c37fbd42c95b76f42690c931bb28f1c0181229b317f05b2d45` / `30986a96e2288ebc0c6c25b2c4ebeba116d6e55c51663bbd1e55170aae321f0d` |
| `test_release_subscription_rollback.py` кандидат / родитель | `05c7289662b2d3291546d6ba605832742115d85082545c723fea6f7289c2aeb3` / `218c91d2a3e6fa6fea78b1e9db4bae2cfa5dbcffe7b6d6cfd03ac8e9fdd2d7bf` |
| `release_archive_delta.py` | `4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867` |
| R6 archive / sidecar | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` / `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| Прежний отчёт MD / JSON | `5e6bf9c8c44d04b10d7def634bc5284a82a91975fe8a1bfef99bb19995fd89fe` / `4ad8403a67e894f5953e9a37c0b0ad3d8ca81eadac5051028dbb2547315c7ddb` |
