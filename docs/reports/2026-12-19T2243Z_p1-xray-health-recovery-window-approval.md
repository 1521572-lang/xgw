# ThinkCentre · P1 · Рабочее окно восстановления Xray и наблюдение watchdog

Владелец в ответ на запрос о согласии на остановку XGW и перезапуск Xray при доступной
местной консоли ответил «делай»; согласие зарегистрировано 19 декабря 2026 г. в 21:57 UTC
(карточка согласования `c010853c…`). Перед изменением шлюза подтверждена активная местная
консоль: локальная сессия `seat0`/`tty2` с графическим сеансом Plasma. Рабочее окно открыто
в **22:03:31 UTC**, завершено в **22:03:48 UTC**: `xgw.service` остановлен в 22:03:34 и
возобновлён в 22:03:46, применение и перезапуск Xray заняли 22:03:38–22:03:45. Итог окна —
**`WINDOW=APPROVED`**, **`XRAY_APPLY=PASS`** (`apply_rc=0`, `state=restart`, `reason=null`),
**`WINDOW_VERIFY=PASS`** (`state=candidate`, `metrics_transport=unix`, `metrics=confirmed`),
**`ROLLBACK=NOT_TRIGGERED`**. Сразу после окна подтверждены точные байты `candidate.json`,
метрики через Unix-сокет, HTTPS через применённый HTTP-вход, активность служб, сохранение
метаданных Xray-файла, неизменность пользовательских конфигураций и отсутствие
незавершённых операций; резервная копия исходного Xray-файла с метаданными побайтно равна
`baseline.json`.

До окна свежий допуск был `DEGRADED` с единственным блокировщиком
**`XGW_GATEWAY_NOT_HEALTHY`** (2 живых / 3 мёртвых / 0 неизмеренных, отказы около 69,6 ч);
за 24 ч журнал содержал 100 отказов подготовки поколения — все `xray_restart_required`, —
при `generation_changed=0` и `rotation_committed=0`. Свежая проекция подтвердила
`reconcile.state=staged`, пустые `remaining_restart_reasons`, `automatic_rotation.reason=null`,
`api_outbound_replacements=2`, `candidate_ports_disjoint=true`, отсутствие смены входов
захвата и `HTTPS=confirmed`; сохранённая пара с отдельным пином прошла
`--verify-rehearsal` (`state=verified`), дрейфа не было.

После окна естественный watchdog наблюдался почти 30 минут (22:05:53–22:35:33 UTC).
Сразу после перезапуска снимок кратковременно показал `HEALTHY` до первых проб, затем
состояние вернулось в `DEGRADED`; далее watchdog естественно выполнил две ротации через API
(22:08:01 и 22:23:56 UTC) и применил смену поколения sing-box. В наблюдении состояние
несколько раз кратковременно становилось свежим `HEALTHY` (22:35:00–22:35:33,
22:36:26, 22:41:16–22:43:19 UTC; 5 живых / 0 мёртвых / 0 неизмеренных, `blocked_by=[]`), но
после каждого такого окна один из участников снова не отвечал: в 22:36:35–22:41:16 UTC и с
22:43:26 UTC наблюдался `DEGRADED` (4 живых / 1 мёртвый / 0 неизмеренных) с единственным
блокировщиком **`XGW_GATEWAY_NOT_HEALTHY`**. Окончательная сверка в 22:46:05 UTC: `DEGRADED`,
4 живых / 1 мёртвый / 0 неизмеренных, возраст мёртвого участника ≈159 с, при этом новых
`generation_prepare_failed` и `xray_restart_required` нет. Устойчивое восстановление не
подтверждено: итог E — **`WATCHDOG=DEGRADED`**, **`HOST_READINESS=BLOCKED`**; рабочий
Linux-архив в этом окне не устанавливался: **`APPLY=SKIPPED`**, **`WORKING_UPDATE=BLOCKED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-health-recovery-window-approval-2026-12-19` |
| SHA ТЗ согласования | `c010853c466290eb411304bf69da67814eb64c4d` |
| Согласие владельца | 19 декабря 2026 г., 21:57 UTC, ответ «делай»; карточка согласования закреплена |
| SHA ТЗ восстановления D–E | `44a21569cf6d150867862b4f5737920ed4531792` |
| Отчёт приёмки A–C | `8b5b2f5dcc20c8db25d237b91be50fed17462f72` — `2026-12-19T2151Z_p1-xray-health-recovery-b5cbbdeb.md` |
| Исходный отчёт о блокировке | `5bc5a4ff399eff53843d3d6fb2282b23b5b2e0a9` — `2026-12-19T2121Z_p1-working-gateway-b5cbbdeb-update.md` |
| Кандидат | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Родитель и предок бандла | `a8707111e85e10563d321334800dc7eb2947bec3` — совпал (`candidate^`) |
| ТЗ бандла | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` |
| SHA-256 бандла | `3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d` |
| SHA-256 candidate.tar | `b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53`; изменены `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` |
| SHA-256 baseline.tar / списка изменённых путей | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` / `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| База рабочего дерева | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Принятый помощник | `46ef3bb6042e377847852da49a43e7cd11915f88` |
| ТЗ последующего рабочего обновления | `dd484753ce3036d98750ca8ee832b25af2a66e8f` |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 210 773 байта, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Xray `26.11.9` amd64 | SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`; `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, systemd 255; гость приёмки A–C: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64; Xray `26.11.9` (go1.27.3, amd64); sing-box `1.14.9` |
| Фактическое окно | начало 2026-12-19 22:03:31 UTC, остановка `xgw.service` 22:03:34–22:03:38, применение/перезапуск Xray 22:03:38–22:03:45, возобновление демона 22:03:46, завершение 22:03:48 UTC |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | закреплены карточка согласования `c010853c…`, ТЗ восстановления `44a21569…`, отчёт A–C `8b5b2f5d…`, исходный отчёт и полный комплект A; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей и `sources.sha256` сверены; `candidate.tar` распакован в восстановленном приватном root-owned каталоге; сохранённая пара и отдельная запись пина сверены |
| `PROJECTION` | **PASS** | свежая проекция перед окном: `reconcile.state=staged`, `remaining_restart_reasons=[]`, `capture_change_required=false`, `automatic_rotation.reason=null`, `reconciled_restart_reasons=[]`, `candidate_ports_disjoint=true`, `api_outbound_replacements=2`; staged-согласование только sniffing существующих capture-входов (`tproxy-in`, `tun-in`), без добавленных/удалённых/неуправляемых входов; строгий план — `no_active_bridge`; `INPUTS_CHANGED` не возникал |
| `ROTATION_PRE` | **PASS (собрано)** | до окна: 10 914 записей за 24 ч, `build_started=115`, `build_discarded=34`, `generation_prepare_failed=100` (все `xray_restart_required`), `generation_changed=0`, `rotation_committed=0`, все `rotation_apply=0`; возраст мёртвых ≈69,6 ч; пригодных путей 27, запасных 32 |
| `HOST_HTTPS` | **PASS** | до окна, сразу после окна и в конце наблюдения `--probe-window` → `https=confirmed`; HTTPS через применённый HTTP-вход Xray проходит |
| `HOST_STABILITY` | **PASS** | до окна Xray использовал проверенный бинарник и ресурсы; перед окном все три службы активны; после окна пользовательские конфигурации и конфигурация sing-box не изменились, Xray-файл сохранил метаданные; далее изменения Xray/sing-box конфигураций внесены только штатной естественной ротацией watchdog |
| `EXPORT` | **REUSED** | использована сохранённая принятая пара из отчёта A–C и отдельная запись пина; новый экспорт не требовался, дрейфа входов нет |
| `XRAY_ASSETS` | **PASS** | фактические SHA-256 активного Xray, `geoip.dat`, `geosite.dat` совпали с закреплёнными; версия `Xray 26.11.9`; фактический исполняемый файл службы совпал с установленным проверенным ядром |
| `VALIDATION` | **REUSED** | пара прошла нативную приёмку A–C; перед окном `--verify-rehearsal` с отдельным пином вернул `state=verified`, `reconcile.state=staged`; `INPUTS_CHANGED`/`BASELINE_CHANGED`/`CANDIDATE_CHANGED` отсутствуют; при дрейфе потребовалась бы новая C |
| `FILE_ROLLBACK` | **REUSED** | файловый возврат пары подтверждён в приёмке A–C; в окне D механизм возврата при отказе трафика присутствовал, но не потребовался |
| `WINDOW` | **APPROVED** | явное согласие владельца от 21:57 UTC; местная консоль подтверждена непосредственно перед изменением; фактическое окно 22:03:31–22:03:48 UTC |
| `XRAY_APPLY` | **PASS** | `XRAY_APPLY_RC=0`; `apply.json`: `state=restart`, `reason=null`; `xgw.service` остановлен и возобновлён штатно; Xray перезапущен и работает; точные байты конфигурации совпали с `candidate.json` |
| `WINDOW_VERIFY` | **PASS** | `WINDOW_VERIFY_RC=0`; `window-result.json`: `state=candidate`, `metrics_transport=unix`, `metrics=confirmed`; `--probe-window` после окна — `confirmed`; службы `xgw` и `xgw-xray` активны, `NRestarts=0`; `pending_restart=false`, `api_dirty=false`, `pending_config=false`, незавершённых core-обновлений и поколений нет |
| `ROLLBACK` | **NOT_TRIGGERED** | `apply_window` вернул штатное применение `restart`; кандидат подтверждён по байтам, метрикам и HTTPS; штатный возврат и ручное восстановление не запускались; резервная копия исходного файла с метаданными сохранена и побайтно равна `baseline.json` |
| `WATCHDOG` | **DEGRADED** | наблюдение 22:05:53–22:35:33 UTC и контрольные сверки до 22:46:05 UTC: естественные ротации через API и смена поколения sing-box выполнены, новых отказов подготовки поколения нет; однако наблюдались повторные переходы `HEALTHY → DEGRADED` (22:36:35–22:41:16 и с 22:43:26 UTC); окончательная сверка 22:46:05 UTC — `DEGRADED`, 4/1/0, `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; принудительное повторное применение не выполнялось |
| `HOST_READINESS` | **BLOCKED** | окончательная сверка 22:46:05 UTC: снимок свежий (`updated_age_s=0,5`), `DEGRADED`, `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`, `alive=4`, `dead=1`, `unmeasured=0`; дерево `BASELINE` 631/631, юниты 10/6, `systemd` 5/5, ярлык и сеансовый entrypoint `MATCH`, `release_bundle` `VALID`/`ABSENT` 1.0.9; Xray `ok`, захват `on`/`connected`; кратковременные свежие `HEALTHY` (22:36:26 и 22:42:36 UTC) не удержались |
| `WORKING_UPDATE` | **BLOCKED** | на момент окончательной сверки блокировщик `XGW_GATEWAY_NOT_HEALTHY` сохраняется; установка принятого Linux-архива в этом окне не выполнялась и требует отдельного ТЗ рабочего обновления `dd484753…` с допуском, резервной копией и проверками после устойчивого `HEALTHY` |
| `APPLY` | **`SKIPPED`** | рабочий Linux-архив в этом окне не устанавливался; установка и резервная копия базы относятся к отдельному ТЗ рабочего обновления |
| `SHUTDOWN` | **REUSED** | одноразовая VM в этом запуске не поднималась; `SHUTDOWN=PASS` относится к приёмке A–C и повторно не перепроверялся |

Первая незавершённая цель — устойчивое восстановление здоровья: после 30-минутного
наблюдения и двух естественных ротаций состояние остаётся нестабильным, окончательная
сверка 22:46:05 UTC — `DEGRADED` (4/1/0), блокировщик `XGW_GATEWAY_NOT_HEALTHY`;
дополнительное принудительное применение не выполнялось. Установка принятого Linux-архива по
отдельному ТЗ `dd484753…` не начиналась: в текущем согласовании разрешены только операции
восстановления Xray D–E, поэтому `APPLY=SKIPPED`.

## Допуск и свежая проверка перед окном

На 22:01–22:02 UTC снимок был свежим (`snapshot_age_s≈6,6`), состояние `DEGRADED`,
единственный блокировщик — `XGW_GATEWAY_NOT_HEALTHY`; дерево установки — `BASELINE`
(`expected=631`, `matched_baseline=631`, `missing=0`, `extra=0`, `drift=0`), юниты — 10
зарегистрированы и 6 совпали (4 ожидаемо отличаются), `systemd` 5/5 подтверждены, без
drop-in и reload-pending, ярлык и сеансовый entrypoint `MATCH`, `release_bundle` —
`source=VALID`, `target=ABSENT`, версия `1.0.9`. Участники: 2 живых, 3 мёртвых, 0
неизмеренных; Xray `ok` (`26.11.9`), sing-box `1.14.9` жив, захват `on`/`connected`
(`lan=true`, `loaded=true`, `blocked=false`, `mode=on`), `pending_restart=false`,
`assembly_state=idle`, `watchdog_phase=complete`. За 24 ч до окна — 10 914 записей,
`build_started=115`, `build_discarded=34`, `generation_prepare_failed=100` (все
`xray_restart_required`), `generation_changed=0`, `rotation_committed=0`, все счётчики
`rotation_apply` равны 0, возраст мёртвых ≈250 616,8 с (~69,6 ч); пригодных путей 27,
пригодных запасных 32.

Проекция на текущих файлах: `reconcile.state=staged`, `metrics_before=tcp`,
`metrics_after=unix`, `remaining_restart_reasons=[]`, `capture_change_required=false`;
`capture.state=sniffing_staged`, изменены только `sniffing` у `tproxy-in` и `tun-in`
(`routeOnly`, `domainsExcluded`), добавленных/удалённых/неуправляемых/дублированных входов
нет; `automatic_rotation.reason=null`, `reconciled_restart_reasons=[]`,
`api_outbound_replacements=2`, `bridge_ports=2`, `configured_bridge_ports=119`,
`candidate_bridge_ports=2`, `candidate_ports_disjoint=true`; строгий план —
`no_active_bridge`; допуск моста: `eligible_dual=2`, `prepared=2`, `total=5`, `unresolved=3`
(все — `missing_inventory_match=3`). Контрольная HTTPS-проба — `confirmed`; проверка
сохранённой пары — `state=verified`, `reconcile.state=staged`; рабочий Xray-файл побайтно
совпал с `baseline.json`. `pending_restart=false`, `api_dirty=false`, `pending_config=false`,
незавершённых core-обновлений и поколений нет; `xray-runtime` совпал с проверенным ядром.

## Рабочее окно D: применение и проверка

В 22:03:15 UTC подтверждена местная консоль: активная локальная сессия
`seat0`/`tty2` с графическим сеансом Plasma, `CanGraphical=yes`; согласие владельца
от 21:57 UTC закреплено карточкой `c010853c…`. В 22:03:31 UTC окно открыто; в 22:03:34
остановлен `xgw.service` (остановка завершена в 22:03:38); после повторной проверки пары
и входов в 22:03:38–22:03:45 применён кандидат штатным механизмом с блокировкой, проверкой
ядром, контролем трафика до/после и возвратом при отказе; в 22:03:46 демон возобновлён;
в 22:03:48 окно завершено (`--probe-window` — `confirmed`). Окно заняло около 17 с;
на время перезапуска Xray возможны кратковременные перерывы VPN/прокси.

Результат применения: `apply.json` — `{"state": "restart", "reason": null}`,
`XRAY_APPLY_RC=0`; `window-result.json` — `state=candidate`, `metrics_transport=unix`,
`metrics=confirmed`, `WINDOW_VERIFY_RC=0`. Сразу после окна:
рабочий Xray-файл побайтно равен `candidate.json`; метаданные файла —
`0640`, владелец `root`, группа `xray`, ACL без посторонних прав — совпали с исходными;
резервная копия исходного файла побайтно равна `baseline.json` и сохранила метаданные;
`config.toml` и `panel.json` не изменились; конфигурация sing-box не изменилась;
`xgw.service` и `xgw-xray.service` активны, `xgw-singbox.service` на момент закрытия окна
ещё активна (поколение `legacy`), `NRestarts=0`. `api_dirty=false`, `pending_config=false`,
`pending_restart=false`, незавершённых поколений и обновлений ядер нет. Откат не
потребовался (`ROLLBACK=NOT_TRIGGERED`); резервная копия и механизм возврата доступны.

## Наблюдение E: естественный watchdog и восстановление

Сразу после перезапуска снимок в 22:03:57 UTC показал `HEALTHY` до завершения первых
проб (участники ещё `unmeasured`); в 22:04:09 UTC после проб состояние вернулось в
`DEGRADED` (2 живых / 3 мёртвых). Далее watchdog работал естественно, без ручного
вмешательства и без принудительного повторного применения:

| Время UTC | Событие |
| --- | --- |
| 22:03:57 | кратковременный `HEALTHY` до первых проб; участники `unmeasured` |
| 22:04:09 | `DEGRADED`, 2 живых / 3 мёртвых после первых проб |
| 22:08:01 | первая естественная ротация через API: замена одного участника; запись Xray-конфигурации штатным rebuild; поколение/ротация зафиксированы |
| 22:08:18–22:08:38 | кратковременный `HEALTHY`, затем `DEGRADED` после проверки очередного участника (1 мёртвый) |
| 22:23:56 | вторая естественная ротация через API после порога 15 мин; замена мёртвого участника; `xray_config_write method=api` |
| 22:24:13–22:25:12 | `HEALTHY`, затем `DEGRADED`: новый участник не прошёл проверку (`TIMEOUT`), 4 живых / 1 мёртвый |
| 22:25:12–22:34:45 | устойчиво `DEGRADED`, 4 живых / 1 мёртвый; новых принудительных действий нет |
| 22:34:50 | естественный переход `DEGRADED → HEALTHY` без вмешательства |
| 22:35:00–22:35:33 | три последовательных свежих снимка `HEALTHY`: 5 живых / 0 мёртвых / 0 неизмеренных; наблюдение остановлено |
| 22:36:26 | итоговая сверка readiness: `HEALTHY`, `ready=true`, `blocked_by=[]`, `alive=5`, `dead=0`, `unmeasured=0`, возраст снимка 7,5 с |
| 22:36:35 | `DEGRADED`: один участник снова не ответил; состояние вернулось в `HEALTHY → DEGRADED` |
| 22:39:58 | контрольная сверка: `DEGRADED`, `ready=false`, `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`, `alive=4`, `dead=1`, `unmeasured=0`, возраст снимка 16,1 с |
| 22:41:16–22:43:19 | естественное восстановление участника: `HEALTHY`, `ready=true`, `alive=5`, `dead=0`, `unmeasured=0`; сверка 22:42:36 UTC — свежий `HEALTHY`, возраст снимка 10,4 с |
| 22:43:26 | `DEGRADED`: один участник снова не ответил; состояние вернулось в `HEALTHY → DEGRADED` |
| 22:46:05 | окончательная сверка по свежему снимку: `DEGRADED`, 4 живых / 1 мёртвый / 0 неизмеренных, `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`, возраст снимка 0,5 с, возраст мёртвого участника ≈159 с |

Сверка 22:36:26 UTC показала свежий `HEALTHY` и пустой `blocked_by`; дерево `BASELINE`
631/631 (`expected=631`, `matched_baseline=631`, `missing=0`, `extra=0`, `drift=0`),
юниты 10/6, `systemd` 5/5, ярлык и сеансовый entrypoint `MATCH`, `release_bundle` —
`source=VALID`, `target=ABSENT`, `1.0.9`. Однако через 9 секунд, в 22:36:35 UTC, один
участник снова отказал; контрольная сверка в 22:39:58 UTC подтвердила `DEGRADED`,
4 живых / 1 мёртвый / 0 неизмеренных, единственный блокировщик — `XGW_GATEWAY_NOT_HEALTHY`
(возраст мёртвого участника ≈190 с, возраст последней ротации ≈949 с). После
естественного восстановления участника в 22:41:16 UTC состояние вернулось в `HEALTHY`,
и сверка 22:42:36 UTC подтвердила свежий `HEALTHY` (5/0/0, `blocked_by=[]`, возраст снимка
10,4 с), однако в 22:43:26 UTC очередной участник снова отказал, и окончательная сверка
22:46:05 UTC показала `DEGRADED` (4 живых / 1 мёртвый / 0 неизмеренных, единственный
блокировщик — `XGW_GATEWAY_NOT_HEALTHY`). Принудительных действий не было; наблюдаемые
повторные колебания требуют устойчивого свежего `HEALTHY` и повторного допуска.

Журнал текущего запуска `xgw.service` за 24 ч на момент контрольной сверки 22:39:58 UTC
(новых событий подготовки/ротации после неё не зафиксировано): 603 записи,
`outside_records=1`; `build_started=8`, `build_discarded=1`, `build_finished=7`,
`generation_prepare_failed=0` (все причины, включая `xray_restart_required`, — 0),
`generation_changed=1`, `rotation_committed=2`, `rotation_build_error=0`,
`watchdog_error=0`; `rotation_apply`: `api=2`, остальные счётчики (`failed`, `rejected`,
`restart`, `restart_deferred`, `rollback`) — 0; секции Xray не требовались
(`unclassified_records=0`). То есть новые отказы подготовки поколения отсутствуют,
причина `xray_restart_required` устранена, а естественная ротация и смена поколения
выполнены.

Активное поколение sing-box — `blue` (`switches_24h=1`, причины переключения —
`servers`, `dns_hosts`, `route`), служба `xgw-singbox-blue.service` активна,
`NRestarts=0`; устаревшая `xgw-singbox.service` после переключения неактивна (штатно),
`xgw-singbox-green.service` отсутствует. Службы `xgw.service` и `xgw-xray.service`
активны, `NRestarts=0`, получили новые `MainPID`/`InvocationID` после окна. Xray `ok`
(`26.11.9`), sing-box `alive=true` (`1.14.9`), захват `on`/`lan=true`/`connected`/
`loaded=true`, `blocked=false`, `mismatch=""`, `fail_mode=closed`; `pending_restart=false`,
`assembly_state=idle`, `assembly_outcome=api`. Контроль HTTPS в конце наблюдения —
`confirmed`; пригодных путей 21, пригодных запасных 26, всего запасных 131
(`last_scan_ok_or_slow=26`); последняя естественная ротация на 22:39:58 UTC — около 949 с
назад.

## Сохранность, метаданные и отсутствие незавершённых операций

Пользовательские `config.toml` и `panel.json` байт-в-байт не изменились за всё окно и
наблюдение; `config.toml`/`panel.json` — единственные пользовательские конфигурации,
затронутые проверками только на чтение. Xray-конфигурация сразу после окна совпала с
`candidate.json`, затем дважды штатно переписана естественной ротацией watchdog
(`method=api`); после естественных ротаций метаданные Xray-файла сохранены: режим `0640`,
владелец `root`, группа `xray`, ACL без изменений. Конфигурация sing-box изменилась
только в рамках естественной смены поколения `blue`. Исходный Xray-файл и его метаданные
сохранены в приватном root-owned каталоге; резервная копия побайтно равна `baseline.json`.
Сохранённая пара и отдельная запись пина целы (манифест и пин сверены). Содержимое пары,
её сумма, закрытые параметры, адреса, имена серверов и журналы в отчёт не включены.

`api_dirty=false`, `pending_config=false`, `pending_restart=false`, `pending_core_updates=[]`,
`generation_pending=false`, `generation_draining=false`; фактический исполняемый файл
Xray совпадает с проверенным установленным ядром. Откат не запускался; принудительных
перезапусков, дополнительных применений и установки Linux-архива не было.

## Вывод

Рабочее окно D выполнено по явному согласию владельца от 21:57 UTC, при подтверждённой
местной консоли, в 22:03:31–22:03:48 UTC. Применение прошло штатно:
**`WINDOW=APPROVED`**, **`XRAY_APPLY=PASS`**, **`WINDOW_VERIFY=PASS`**
(`state=candidate`, `metrics_transport=unix`, `metrics=confirmed`), байты конфигурации
совпали с кандидатом, HTTPS подтверждён, метаданные сохранены, резервная копия исходного
файла проверена, **`ROLLBACK=NOT_TRIGGERED`**. Естественный watchdog за почти 30 минут
наблюдения устранил прежнюю причину `xray_restart_required`: новых
`generation_prepare_failed` нет, выполнены две ротации через API
(`rotation_committed=2`, `rotation_apply.api=2`) и смена поколения sing-box
(`generation_changed=1`, активное поколение `blue`). Однако устойчивого `HEALTHY` не
получено: состояние несколько раз кратковременно становилось свежим `HEALTHY`
(22:35:00–22:35:33, 22:36:26, 22:41:16–22:43:19 UTC), но после каждого окна один из
участников снова отказывал; окончательная сверка 22:46:05 UTC — `DEGRADED` (4 живых /
1 мёртвый / 0 неизмеренных) с единственным блокировщиком `XGW_GATEWAY_NOT_HEALTHY`
(возраст мёртвого участника ≈159 с). Захват `on`/`connected` и HTTPS `confirmed`
сохраняются, Xray `ok`, sing-box активен в поколении `blue`. Итог E —
**`WATCHDOG=DEGRADED`**, **`HOST_READINESS=BLOCKED`**, **`WORKING_UPDATE=BLOCKED`**;
принятый Linux-архив не устанавливался — **`APPLY=SKIPPED`**. Дополнительное
принудительное применение не выполнялось; переход к рабочему обновлению `dd484753…`
требует устойчивого свежего `HEALTHY`, отдельного допуска и резервной копии.
