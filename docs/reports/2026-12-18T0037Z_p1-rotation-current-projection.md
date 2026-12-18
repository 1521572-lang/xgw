# ThinkCentre · P1 · Текущая проекция ротации после отказов подготовки Xray

Свежий снимок, суточный журнал одного запуска `xgw.service` и расчёт текущего плана
ротации на текущих файлах рабочего ThinkCentre. Снимок свежий (`fresh`, возраст 8,5–12,9 с),
`DEGRADED`, 2 живых и 3 мёртвых участника, единственная причина —
`XGW_GATEWAY_NOT_HEALTHY`; поле решения ротации в снимке отсутствует
(`decision_status=not_reported`, `decision=null`), старейший и новейший зафиксированный
отказ — 86 834,7 с (~24 ч 07 мин) назад. За 24 часа журнал содержит 9 889 записей:
126 попыток сборки, 63 отброшенных сборки, 86 отказов подготовки поколения — **все 86
по причине `xray_restart_required`**, секции Xray в старых сообщениях не распознаны
(`unclassified_records=86`), завершённых замен 0. За 30 минут — 135 записей, 1 попытка
сборки и 1 отказ подготовки (`xray_restart_required`), замен 0; последнее такое событие —
1318,0 с (21 мин 58 с) назад. Текущая проекция на обычном пользователе вернула
`state=unavailable` / `XRAY_PROJECTION_UNAVAILABLE` (конфигурация недоступна для чтения);
разрешённый карточкой fallback `sudo -n` дал `state=projected`: строгий план имеет причину
`no_active_bridge`, автоматический план — `reason=null`, `api_outbound_replacements=2`,
`candidate_ports_disjoint=true`; до согласования секции `metrics`, `основные inbounds`,
`основные outbounds` требуют перезапуска, **после моделируемого согласования
`reconciled_restart_reasons=[]` и `remaining_restart_reasons=[]` — секций, требующих
перезапуска, не остаётся**; `reconcile.state=staged` (снимок sniffing для `tproxy-in` и
`tun-in`), `capture_change_required=false`. `PIN`, `IMAGE`, `PACKAGES`, `TARGET` 14/14,
`REGRESSION` 81/81, `PROJECTION` 71/71 (1 deselected), `CURRENT_PROJECTION`,
`HOST_EVIDENCE_1800`, `HOST_EVIDENCE_86400`, `SHUTDOWN` — **PASS** (оба `HOST_EVIDENCE`
вернули RC=1 штатно для неготового снимка; JSON корректен); на шлюзе только чтения —
**`APPLY=SKIPPED`**. Итог — **`PASS`** (проекция — модель на текущих файлах, не
выполненная замена; сырые конфигурации, журнал и идентификаторы запуска не публикуются).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-current-projection-2026-12-18-74cbe49e` |
| SHA ТЗ (коммит публикации карточки) | `10431ff61771f2b9ac2795b01eb7b4a73e46453b` |
| Предыдущий отчёт очереди | `765fe09a72d1c4c5ded5fb46ec3da3ee80c45015` — `2026-12-18T0017Z_p1-rotation-journal-window.md`, входит в ТЗ |
| Кандидат | `74cbe49e2ad00bef0b942ad722c3d2e882e7b4a0` |
| Родитель и предок бандла | `e8ceeae072fc277a5cafdd842ef08e41ae30aff0` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/rotation-current-projection-evidence-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `06a172a98ab4d7b74daa49d70ebc7cecd76ae0eca8434183a3031b6423dc52af` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a8c5659fdbe6e94a785cff74fbef1a5ca55bbd5d4925f19d580cc77869c06080` — изменены 2 файла: `docs/helpers/install_code_runtime.py`, `tests/test_install_code_runtime.py` (`35086eaf1869af1462895611c6e333fb77869e725e5c069cdd12650b0335a506`); сверен на хосте и в госте |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; `boot_id` гостя `2c96f1a3-db7e-41ce-921b-8fc76400d0a6`; запуск `xgw.service` на шлюзе — `2026-12-11 13:10:53 MSK`, тот же `MainPID` до и после чтений |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/install_code_runtime.py` и `tests/test_install_code_runtime.py`; SHA-256 `candidate.tar` и `sources.sha256` сверены |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,44 % allocated); SHA-256 принятого qcow2 совпал до и после; гость без сети (`-nic none`, только `lo`), входы — на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`) |
| `PACKAGES` | **PASS** | `PACKAGES=PASS`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS` (`6.8.0-155.155`), `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `TARGET` | **PASS** | **14 passed, 44 deselected in 10.70s**, RC=0 (`tests/test_install_code_runtime.py -k rotation_evidence`): оба окна журнала и признаки решения; текущий план; сохранение исторических счётчиков при недоступном расчёте; пропуск расчёта при устаревшем снимке |
| `REGRESSION` | **PASS** | **81 passed in 3.96s**, RC=0: `tests/test_install_code_runtime.py` + `tests/test_rotation_journal.py` + `tests/test_install_code_readiness.py`; `FINAL_INPUT_SHA_RC=0` |
| `PROJECTION` | **PASS** | `tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'`: собрано 72, исключён 1, **71 passed, 1 deselected in 4.70s**, RC=0 |
| `CURRENT_PROJECTION` | **PASS** | на обычном пользователе `state=unavailable`, `reason=XRAY_PROJECTION_UNAVAILABLE` (конфигурация недоступна для чтения); разрешённый fallback `sudo -n` для этой команды дал `state=projected`: строгий план — `reason=no_active_bridge`; автоматический план — `reason=null`, `api_outbound_replacements=2`, `candidate_ports_disjoint=true`; `reconcile.state=staged`; после согласования `reconciled_restart_reasons=[]` и `remaining_restart_reasons=[]`; `INPUTS_CHANGED` не возникал, повтор со свежим снимком не потребовался |
| `HOST_EVIDENCE_1800` | **PASS (RC=1, JSON корректен)** | окно 1800 с; снимок свежий, возраст 8,5 с; `snapshot_not_fresh` отсутствует; `DEGRADED`, причина `XGW_GATEWAY_NOT_HEALTHY`; `decision_status=not_reported`; 135 записей в окне, 9754 вне; 1 попытка сборки, 1 отказ подготовки (`xray_restart_required`), замен 0; `RC=1` — штатный код помощника для неготового снимка |
| `HOST_EVIDENCE_86400` | **PASS (RC=1, JSON корректен)** | окно 86 400 с; снимок свежий, возраст 10,6 с (обычное чтение) и 12,9 с (чтение с расчётом); 9 889 записей, 0 вне окна; 126 попыток сборки, 63 отброшенных, 86 отказов подготовки (`xray_restart_required`), замен 0; `decision_status=not_reported`; `RC=1` — тот же штатный код для неготового снимка |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~1 мин 49 с, от `POWEROFF_REQUEST` до `reboot: Power down` ~7,4 с |
| `APPLY` | **`SKIPPED`** | на шлюзе только чтения; установка, перезапуск, правки конфигурации/юнитов не выполнялись |

Незавершённых фаз нет. Оба `HOST_EVIDENCE` вернули RC=1 не из-за сбоя: помощник печатает
JSON и возвращает 0 только при `ready=true`, а снимок `DEGRADED` с
`XGW_GATEWAY_NOT_HEALTHY`.

## `CURRENT_PROJECTION`: расчёт плана на текущих файлах

Первый запуск суточного чтения от обычного пользователя дал
`current_projection={"state":"unavailable","reason":"XRAY_PROJECTION_UNAVAILABLE"}` —
конфигурация недоступна для чтения без дополнительных прав. Карточка разрешает для этой
команды ранее согласованный `sudo -n`; повторный запуск той же команды с `sudo -n`
(тот же снимок и журнал) вернул `RC=1` (снимок не готов) и корректный JSON с
`current_projection.state="projected"`. Ниже — агрегаты успешного расчёта.

| Показатель | Значение |
| --- | --- |
| `current_projection.state` | `projected` (причина отсутствует); `INPUTS_CHANGED` не возникал |
| Строгий план (`plan.rotation`) | `reason=no_active_bridge`; `bridge_ports=2`, `configured_bridge_ports=119` |
| Автоматический план (`plan.automatic_rotation`) | `reason=null`; `bridge_ports=2`, `configured_bridge_ports=119`, `candidate_bridge_ports=2`; `candidate_ports_disjoint=true`; `api_outbound_replacements=2` |
| Секции автоматического плана **до** моделируемого согласования (`baseline_restart_reasons`) | `["секция metrics", "основные inbounds", "основные outbounds"]` |
| Секции автоматического плана **после** моделируемого согласования (`reconciled_restart_reasons`) | `[]` — **ни одна секция не требует перезапуска** |
| `plan.reconcile` | `state=staged`; `metrics_before=tcp`, `metrics_after=unix`; `capture_change_required=false`; `restart_reasons=["секция metrics","основные inbounds","основные outbounds"]`; `remaining_restart_reasons=[]` |
| `plan.reconcile.capture` | `state=sniffing_staged`; `changed`: `tproxy-in` — `["sniffing"]`, `tun-in` — `["sniffing"]`; поля `sniffing_fields`: `routeOnly`, `domainsExcluded` для обоих; `added=[]`, `removed=[]`, `unmanaged_or_duplicate=false` |
| `plan.admission` | `core_mode=auto`; `bridge_admission`: `eligible_dual=3`, `prepared=2`, `total=5`, `unresolved=2`; `bridge_unresolved_reasons.missing_inventory_match=2` (остальные 0); инвентарь подписок: `disabled=9`, `dual=106`, `filtered=1`, `pinned_xray=0`, `singbox=0`, `xray=90` |

Ответ на вопрос карточки: до моделируемого согласования автоматический план содержит три
группы причин перезапуска (`секция metrics`, `основные inbounds`, `основные outbounds`);
после согласования `reconciled_restart_reasons=[]` и `remaining_restart_reasons=[]` —
секций, требующих перезапуска, не остаётся. Строгий план без автоматического исключения
имеет причину `no_active_bridge`; автоматический вариант снимает это ограничение и
показывает 2 замены outbound через API при непересекающихся портах кандидата
(`candidate_ports_disjoint=true`, 2 порта кандидата против 119 настроенных). Это
**модель на текущих файлах**, а не выполненная замена: в журнале завершённых замен 0.

## Снимок, журнал и окна

Снимок и журнал для обоих окон — одни и те же; `InvocationID`, `MainPID` и время старта
`xgw.service` сверены до и после чтений и не менялись; запрос журнала — `journalctl -b`
по `xgw.service` с фильтром `InvocationID` за 86 401 с, `JOURNAL RC=0`, 9 889 записей,
`stderr` пуст; чтение выполнено обычным пользователем. Для 30-минутного окна 9 754 записи
вне окна — ожидаемое отсечение из суточного файла; для 24-часового `outside_records=0`.
Признаков усечения журнала не выявлено: все записи с метками времени, `invalid_json=0`,
самая ранняя запись 24-часового окна имеет возраст 86 380,26 с (на ~19,7 с позже начала
окна), самая поздняя — 0,77 с.

| Показатель | 30 минут | 24 часа |
| --- | --- | --- |
| Снимок | свежий, возраст 8,5 с; `DEGRADED`; 2 живых / 3 мёртвых / 0 неизмеренных; `XGW_GATEWAY_NOT_HEALTHY`; `decision_status=not_reported` | свежий, возраст 10,6 с (обычное чтение) / 12,9 с (с расчётом); те же состояние, участники и причина |
| Отказы | старейший и новейший зафиксированный отказ — 86 834,7 с (~24 ч 07 мин); `eligible_paths=26`, `eligible_spares=35`; `last_rotation_age_s=null`; `assembly_state=idle`, `watchdog_phase=complete`; `replacement_unavailable_reported=false`; запасных 74, последнее сканирование 37 | то же |
| Запрошенная / фактическая длительность | 1800 с / 1800 с | 86 400 с / 86 400 с |
| Отсечение до запуска (`clipped_to_invocation`) | `false` | `false` |
| Записей в окне / вне окна | 135 / 9754 | 9 889 / 0 |
| Возраст самой ранней / самой поздней записи | 1793,48 с (29 мин 53,5 с) / 0,77 с | 86 380,26 с (23 ч 59 мин 40,3 с) / 0,77 с |
| Размах записей | 1792,71 с | 86 379,49 с |
| Попытки сборки (`build_started`) | 1 | 126 |
| Отброшено сборок (`build_discarded`) | 0 | 63 |
| Завершено сборок (`build_finished`) | 0 | 0 |
| Отказов подготовки поколения (`generation_prepare_failed`) | 1 | 86 |
| — причина `xray_restart_required` | 1 | 86 |
| — остальные причины | 0 | 0 |
| Завершённые замены (`rotation_committed`, `generation_changed`) | 0 / 0 | 0 / 0 |
| `rotation_apply` (`api`, `failed`, `rejected`, `restart`, `restart_deferred`, `rollback`) | все 0 | все 0 |
| `rotation_build_error` / `watchdog_error` | 0 / 0 | 0 / 0 |
| Распознанные секции Xray (`xray_restart_required_sections.counts`) | все 0; `unclassified_records=1` | все 0; `unclassified_records=86` |
| Возраст последнего события `xray_restart_required` | 1318,00 с (21 мин 58 с) | 1318,00 с |
| Возраст последнего распознанного события (`generation_prepare_failed`) | 1318,00 с | 1318,00 с |
| Возраст `build_started` / `build_discarded` | 1335,94 с / — | 1335,94 с / 2620,17 с |

Во всех старых сообщениях `xray_restart_required` секции Xray не распознаны
(`unclassified_records` 1 и 86, все секционные счётчики 0); поле `decision_status` взято
из снимка — `not_reported` (решение в базе `1914cda3` отсутствует). За 24 часа все 86
отказов подготовки имели причину `xray_restart_required`, попытки сборки (126) и
отброшенные сборки (63) не дали ни одной завершённой замены; за последние 30 минут —
1 попытка, 1 отказ `xray_restart_required`, замен 0; после последнего события
`xray_restart_required` (21 мин 58 с назад) новых попыток подготовки не было. Текущий
расчёт на файлах показывает, что при автоматическом плане и моделируемом согласовании
секций, требующих перезапуска, не остаётся (`reconciled_restart_reasons=[]`), а API-замен
две; однако это проект, а не совершённая ротация.

## Изоляция, сохранность и рабочий шлюз

Гость запущен без сети (`-nic none`, только `lo`), входы — только для чтения; модульные
тесты живой systemd не опрашивали. На рабочем ThinkCentre выполнялись только чтения:
`systemctl show`, копия свежего файла состояния, `journalctl`, два запуска
`install_code_runtime rotation-evidence` (суточный — с `--projection-root /`), и
разрешённый `sudo -n`-повтор только для команды расчёта, после того как обычное чтение
конфигурации вернуло `XRAY_PROJECTION_UNAVAILABLE`. Установка, перезапуск, правки
конфигурации и unit-файлов не выполнялись. `InvocationID`, `MainPID` и время старта
`xgw.service` совпали до и после; контрольные суммы конфигурационных файлов шлюза и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали. Сырые конфигурации, снимок, журнал и идентификатор запуска
сохранены в закрытом локальном каталоге и не публикуются; в отчёт вошли только агрегаты.
Временные каталоги чтения, pin-каталог, распакованные исходники, диски, seed и оверлей
удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Снимок свежий (`DEGRADED`, 2 живых и 3 мёртвых участника, причина
`XGW_GATEWAY_NOT_HEALTHY`, поле решения отсутствует — `decision_status=not_reported`,
старейший отказ 86 834,7 с назад). За 24 часа журнал (9 889 записей) показывает 126
попыток сборки, 63 отброшенных сборки и 86 отказов подготовки поколения — все по причине
`xray_restart_required`, без распознанных секций Xray и без завершённых замен; за 30 минут
(135 записей) — 1 попытка, 1 отказ `xray_restart_required`, замен 0, последнее такое
событие 21 мин 58 с назад. Текущий расчёт плана на файлах (после разрешённого `sudo -n`
для недоступной обычному чтению конфигурации) дал `state=projected`: строгий план —
`no_active_bridge`, автоматический — `reason=null`, `api_outbound_replacements=2`,
`candidate_ports_disjoint=true`; до согласования требуют перезапуска секции `metrics`,
`основные inbounds`, `основные outbounds`, после моделируемого согласования
`reconciled_restart_reasons=[]` и `remaining_restart_reasons=[]` — требующих перезапуска
секций не остаётся; `reconcile.state=staged` со снимком sniffing. Усечения журнала нет;
модульные проверки 14/14, 81/81 и 71/71; гость выключен штатно, принятый образ и входы не
изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
