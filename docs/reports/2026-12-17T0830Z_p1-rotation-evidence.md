# ThinkCentre · P1 · Подтверждение причины остановки ротации

Проверка причины отсутствия решения ротации в свежем снимке рабочего шлюза: новый режим
`install_code_runtime rotation-evidence` сопоставляет приватный снимок `status.json` с
журналом того же запуска `xgw.service` за предшествующие 30 минут и выводит только
агрегаты. В одноразовой VM подтверждены `TARGET` 5/5 и `REGRESSION` 72/72; на рабочем шлюзе
выполнены только чтения снимка и журнала с проверкой неизменности `InvocationID` и времени
запуска до и после чтений. Установочное окно не открывалось. Итог — **`PASS`** (свидетельства
собраны; готовность шлюза остаётся `DEGRADED`): `PIN=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`TARGET` 5/5, `REGRESSION` 72/72 (0 пропусков), `HOST_EVIDENCE` — данные сформированы
(`RC=1` из-за `ready=false`, `XGW_GATEWAY_NOT_HEALTHY`): `decision_status=not_reported`,
`decision=null`, `watchdog_phase=complete`, участники 2 alive / 3 dead / 0 unmeasured; в окне
102 записи, `xray_restart_required=0` (возраст последнего события `null`), завершённых замен
0, упомянутых секций Xray нет; `SHUTDOWN=PASS`; **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-evidence-2026-12-17-cd5ac857` |
| SHA ТЗ (коммит публикации карточки) | `6777e8d77b5886cc7e2aa01084618698eceba2fd` |
| Предыдущий отчёт очереди | `e1ea91da84a80c9bd64f7ff87b130aa6a213c7de` — `2026-12-17T0805Z_p1-release-unit-provenance.md`, входит в ТЗ |
| Кандидат | `cd5ac85732dfa5f6e2189aee9c92f13b7ae9a82d` |
| Родитель и предок бандла | `551132693635dc20e402fda5dd0d30259307e1a6` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/rotation-evidence-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `90b5b08ac64a77e540f963305949debed320d47e451bee86fc2f24c64a3e86b9` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `96a707718ff416dc6484911da5dbd33b9b1e96a6e98b0bbfdc7d08c3a2c852bd` — сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `35086eaf1869af1462895611c6e333fb77869e725e5c069cdd12650b0335a506` — ровно 2 файла: `docs/helpers/install_code_runtime.py`, `tests/test_install_code_runtime.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `882f9a50-ea8c-4531-806e-c8956d407a8f` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 2 ожидаемых файла; SHA-256 `candidate.tar` и `sources.sha256` сверены на хосте и в госте (до и после прогона) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 0,42 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `TARGET` | **PASS** | 5 passed, 0 failed, 0 errors, 0 skipped (44 deselected) за 1,72 с; JUnit: 5 тестов, 0 ошибок |
| `REGRESSION` | **PASS** | 72 passed, 0 failed, 0 errors, 0 skipped за 2,82 с: `test_install_code_runtime` 49, `test_rotation_journal` 16, `test_install_code_readiness` 7 |
| `HOST_EVIDENCE` | **данные сформированы (RC=1)** | RC=1 из-за `ready=false` (`state=DEGRADED`, причина `XGW_GATEWAY_NOT_HEALTHY`), не из-за ошибки чтения; `EVIDENCE.json` сформирован. `snapshot_time_state=fresh` (возраст 5,9 с), `watchdog_phase=complete`, **`decision_status=not_reported`**, **`decision=null`**; `InvocationID` и время запуска `xgw.service` до/после чтений совпали (`META_STABLE=PASS`); снимок и журнал читались из закрытого временного каталога |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от `POWEROFF_REQUEST` (08:24:14Z) до `reboot: Power down` — около 5,5 с; от запуска QEMU до выхода — около 1 мин 41 с |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет. `HOST_EVIDENCE RC=1` не является отказом чтения: помощник возвращает
код 1, когда снимок не `ready` (`state=DEGRADED`, `XGW_GATEWAY_NOT_HEALTHY`), при этом
`EVIDENCE.json` записан полностью.

## TARGET и REGRESSION

Кандидат меняет только `docs/helpers/install_code_runtime.py` и
`tests/test_install_code_runtime.py` (2 файла). Добавлен режим `rotation-evidence`: он
читает снимок, отделяет статус решения (`reported`, `not_reported`, `unrecognized`,
`watchdog_incomplete`, `snapshot_not_fresh`) от значения `decision`, а журнал ограничивает
полуоткрытым окном `[updated − 30 мин, updated)` и фильтрует по `InvocationID`.
Классификация причины из журнала (`generation_prepare_failures`) сохраняется как
свидетельство наблюдаемого события; при устаревшем снимке журнал не привязывается
(`snapshot_not_fresh`).

- `TARGET`: `test_rotation_evidence_separates_decision_and_preceding_journal` — 5 passed,
  44 deselected за 1,72 с; покрыты `not_reported`, `unrecognized`, `reported` (`no_plan`),
  `watchdog_incomplete` и `snapshot_not_fresh`; границы окна и `InvocationID` проверяются
  независимо, приватные строки не попадают в вывод.
- `REGRESSION`: 72 passed за 2,82 с, пропусков нет.
  `test_install_code_runtime.py` 49, `test_rotation_journal.py` 16,
  `test_install_code_readiness.py` 7 (`collected 72 items`).

## Снимок и журнал рабочего шлюза

Чтения выполнены из закрытого временного каталога обычным пользователем; исходные снимок
и журнал не публикуются и оставлены в закрытых локальных артефактах. Перед чтением
проверено, что снимок не старше запуска `xgw.service`; `InvocationID`, `MainPID` и время
запуска сверены до и после чтений и не менялись.

- **Снимок:** свежий (`snapshot_time_state=fresh`, возраст 5,9 с), `state=DEGRADED`,
  `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `replacement_unavailable_reported=false`.
  `watchdog_phase=complete`, `assembly_state=idle`, `assembly_outcome=null`,
  `last_rotation_age_s=null`.
  **`decision_status=not_reported`**, **`decision=null`**. Это означает, что в снимке
  отсутствует поле `selection.rotation_decision`: рабочая ревизия `1914cda3` выпущена до
  его публикации, поэтому решение не заявлено (это не `reported` и не `unrecognized`).
- **Участники и запасы:** участники — 2 alive, 3 dead, 0 unmeasured; возраст известен для
  3 мёртвых участников; запасные — 47/74 (`last_scan_ok_or_slow`); `eligible_paths=33`,
  `eligible_spares=41`, `other_eligible_paths=33`.
- **Журнал того же запуска:** запрос охватил 35 минут; в 30-минутное окно снимка вошли
  **102 записи** (`outside_records=19`, `records_without_timestamp=0`, `invalid_json=0`),
  длительность окна 1800 с, размах записей 1767,2 с; возраст самой новой записи 18,2 с,
  самой старой — 1785,4 с.
- **Наблюдаемые события:** `generation_prepare_failed=0`, **`xray_restart_required=0`**,
  **возраст последнего такого события — `null`**; все остальные категории отказов
  подготовки — 0. Завершённых замен нет: **`rotation_committed=0`**; все исходы
  `rotation_apply` (`api`, `restart`, `restart_deferred`, `rejected`, `rollback`,
  `failed`) — 0; распознанных событий журнала нет (`last_recognized_event=null`).
- **Секции Xray:** разрешённые названия из сводки — `api`, `burstObservatory`, `dns`,
  `inbounds`, `log`, `metrics`, `outbounds`, `policy`, `stats`; счётчики всех секций — 0,
  `unclassified_records=0`. В этом окне упомянутых секций Xray нет.

Таким образом, в 30-минутном окне перед снимком **отказ `xray_restart_required` не
наблюдается**, завершённых замен не было, упомянутых секций Xray нет. Причина
`decision=null` в снимке подтверждена как отсутствие публикуемого поля
`selection.rotation_decision` в работающей ревизии (`decision_status=not_reported`), а не
как отказ подготовки смены поколения или зафиксированная замена. При первом чтении снимок
попал на промежуточную фазу watchdog `checks` (`decision_status=watchdog_incomplete`);
чтение повторено на следующем завершённом свежем снимке того же запуска; в отчёт
включён результат завершённого снимка.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. `candidate.tar` и `sources.sha256`
переданы на отдельном диске только для чтения; после прогона их SHA-256 сверены
повторно; входы не изменялись. Сеть в госте не использовалась.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
08:24:14Z, `reboot: Power down` примерно через 5,5 с, QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,42 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0. Логи, JUnit (`TARGET.xml`,
`REGRESSION.xml`), `PACKAGES.log` и `versions.txt` сохранены локально; сырые снимок и
журнал оставлены в закрытых локальных артефактах.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали с предыдущим снимком и остались прежними после чтений; таймеры,
очереди, unit-файлы и файлы шлюза не изменялись. Одноразовая копия, `seed.iso`, обменный
диск, распакованный кандидат и временные каталоги удалены. Для рабочего шлюза —
**`APPLY=SKIPPED`**.

## Вывод

Кандидат `cd5ac857` добавляет `rotation-evidence`: он сопоставляет свежий снимок с
журналом того же запуска за 30 минут, разделяет статус и значение решения, сохраняет
причину из журнала как наблюдаемое событие и не публикует приватные строки. `TARGET` 5/5
и `REGRESSION` 72/72 без пропусков. На рабочем шлюзе снимок свежий, но `DEGRADED`
(`XGW_GATEWAY_NOT_HEALTHY`); `watchdog_phase=complete`, `decision_status=not_reported`,
`decision=null` — поле `selection.rotation_decision` отсутствует в работающей ревизии.
В 30-минутном окне журнала 102 записи, `xray_restart_required=0` (возраст `null`),
завершённых замен 0; разрешённые секции Xray (`api`, `burstObservatory`, `dns`, `inbounds`,
`log`, `metrics`, `outbounds`, `policy`, `stats`) не упомянуты. Гость завершён штатно
(`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог проверки —
**`PASS`**.
