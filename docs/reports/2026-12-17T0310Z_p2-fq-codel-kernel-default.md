# ThinkCentre · P2 · Возврат очереди fq_codel, назначенной ядром

Проверка `docs/helpers/fq_codel_default_capture.py`: снимок неявной корневой `fq_codel` с
handle `0:` на том же прямом устройстве (идентичность: интерфейс, link, путь устройства, boot_id,
netns; `default_qdisc=fq_codel`; пустые фильтры), план возврата из `fq_codel_restore` в режиме
`kernel_default` (`tc qdisc del dev … root`) и два цикла «CAKE → отказ проверки → возврат →
`restored`» на изолированном эмулируемом e1000. На хосте WAN опрашивался только на чтение.
Итог — **`PASS`**: `TARGET` 11/11, `REGRESSION` 42/42, `NATIVE_KERNEL_DEFAULT=PASS` (оба цикла
подтвердили CAKE и `restored`), `WAN_DEFAULT=captured`; гость завершён штатно (`SHUTDOWN=PASS`);
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-kernel-default-2026-12-17-a4af1749` |
| SHA ТЗ (коммит публикации карточки) | `ee2cde918dcc8ce353a1f8b3eca5f4d8a5162756` |
| Предыдущий отчёт очереди | `3295fd8710c258cff75ef03e48d844b8cbba29fc` — предок ТЗ (`2026-12-17T0245Z_p2-fq-codel-restore-r2.md`) |
| Кандидат | `a4af1749a392c89c3444213579de9e7bc3faf9a3` |
| Родитель и предок бандла | `d633cba63bac5e35990d8fb86e8ecea7d56c40ad` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/fq-codel-kernel-default-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `81b49285e8c56fc563434a6a6ab606a588ea0ff04ab31a7c45170f0e3687fa54` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `1eb99226ba269a5b2df39dbe28bf5d612e38a082b4020f6362c4a10f82ada3c8` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/fq_codel_default_capture.py`, `tests/test_fq_codel_default_capture.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0-1ubuntu6.4 (`ip`/`tc` 6.1.0), Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 2.12.0; `boot_id` `f1db7118-ae9a-40d0-927a-9803b5e46c87` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; в госте ровно два интерфейса (`lo` и e1000 с закреплённым MAC), default-маршрутов IPv4/IPv6 нет |
| `TARGET` | **PASS** | 11 passed, 0 failed, 0 errors, 0 skipped за 2,78 с (`tests/test_fq_codel_default_capture.py`); JUnit: 11 tests, 0 failures |
| `REGRESSION` | **PASS** | 42 passed, 0 failed, 0 errors, 0 skipped за 2,41 с: `test_fq_codel_restore` 21, `test_m4a_cake_bench` 2, `test_m4a_cake_compare` 11, `test_wan_sqm_snapshot` 8 |
| `NATIVE_KERNEL_DEFAULT` | **PASS** | оба цикла: CAKE подтверждена, проверка изменившейся очереди → `blocked`/`expected_fq_codel_root` (код 1), план `planned`/`kernel_default`, после `tc qdisc del dev … root` — `{"status":"restored"}`; `NATIVE_KERNEL_DEFAULT=PASS`, RC=0 |
| `WAN_DEFAULT` | **PASS** | read-only снимок WAN на хосте: `status=captured`, RC=0; снимок с идентификаторами устройства и параметрами очереди сохранён локально и в отчёт не переносится |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~14,8 с |

Незавершённых фаз нет; первое недоступное условие отсутствует (модуль CAKE доступен, ядро
назначает `fq_codel` с handle `0:`, устройство прямое). `FINAL_INPUT_SHA_RC=0` — входы после
прогона не изменились.

## TARGET: 11/11

- `test_capture_queries_only_root_and_filters_and_ignores_counters`: ровно три вызова `tc`
  (`qdisc -j -d`, `filter show root`, повторный `qdisc -j -d`), счётчики (`packets`) в снимок не
  входят; `status=captured`, `schema=1`, `queue={"handle":"0:","options":…}`; `verify` с тем же
  снимком проходит.
- `test_capture_rejects_changes_and_unsupported_config` (5 параметров): смена `ifindex/iflink`
  (интерфейс/устройство) → `device_changed`; явный handle (`1a:`) → `expected_implicit_root`;
  изменение опций очереди → `queue_changed_during_capture`; смена `default_qdisc` во время
  снимка → `queue_changed_during_capture`; непустые фильтры → `expected_empty_root_filters`.
- `test_restore_verification_reports_mismatched_evidence` (3): несовпадение `schema` →
  `invalid_baseline`; `identity` (интерфейс, link, путь устройства, `boot_id`, netns — то есть и
  снимок с другой машины/пространства имён) → `device_changed`; `queue` (handle или опции) →
  `queue_changed`.
- `test_bad_initial_state_is_rejected_before_running_tc` (2): `default_qdisc != fq_codel` →
  `kernel_default_is_not_fq_codel`; отсутствие `device` (не прямое устройство) →
  `expected_direct_device`; `tc` при этом не запускается.

## NATIVE_KERNEL_DEFAULT: два цикла на изолированном e1000

Гость запущен с одним эмулируемым e1000 на отдельном hubport без второго порта и без
`user`/`tap`/`bridge`/внешнего backend; QEMU предупредил, что hub не подключён к сети хоста
(ожидаемо для изоляции). В госте ровно два интерфейса — `lo` и e1000 с закреплённым MAC;
default-маршрутов IPv4/IPv6 нет; `net.core.default_qdisc=fq_codel`; интерфейс поднят; после
удаления временной корневой очереди ядро назначило `fq_codel` с handle `0:`. Снимок
`NATIVE-BEFORE.json` (локально) — `captured`: прямая идентичность устройства, `queue.handle=0:`,
`filters=[]`. План `NATIVE-PLAN.json` — `planned`, `mode=kernel_default`, argv
`tc qdisc del dev <lab> root`; интерфейс, MAC, путь PCI-устройства, netns inode и параметры
очереди в отчёт не переносятся и сохранены локально в логах и артефактах.

| Цикл | CAKE | Проверка после CAKE | Возврат по плану | Проверка после возврата |
| --- | --- | --- | --- | --- |
| 1 | `tc qdisc replace … root handle 2a: cake bandwidth 10mbit` — PASS; `SWITCHED-1` содержит корень `cake` | `blocked`, `reason=expected_fq_codel_root`, код 1 | `tc qdisc del dev <lab> root` — код 0 | `NATIVE-RESTORE-1`: `{"status":"restored"}`; идентичность и `queue` совпали с `before` |
| 2 | PASS; `SWITCHED-2` содержит корень `cake` | `blocked`, `reason=expected_fq_codel_root`, код 1 | код 0 | `NATIVE-RESTORE-2`: `{"status":"restored"}`; идентичность и `queue` совпали с `before` |

Итог: `NATIVE_KERNEL_DEFAULT=PASS`, RC=0 — оба исхода (цикл 1 и цикл 2) подтвердили очередь CAKE
и возврат к неявной `fq_codel` с handle `0:` на том же устройстве. При недоступности CAKE или
ином очереди ядра предполагался бы `BLOCKED` с первым недоступным условием; этого не
потребовалось. Замечание: из-за `systemd-networkd-wait-online` на изолированном e1000 без
носителя загрузка до `cloud-init` заняла ~151 с, затем тесты и NATIVE прошли за ~17 с.

## WAN_DEFAULT и приватность

На хосте ThinkCentre снимок WAN снят только на чтение (`fq_codel_default_capture`): RC=0,
`status=captured`. В отчёт перенесён только этот результат; `WAN-DEFAULT.json`
(идентификатор интерфейса, путь устройства, boot_id, netns inode, параметры очереди) сохранён
локально в `logs/` и не публикуется. Рабочий WAN не менялся, очередь не переключалась.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 с изолированным e1000,
x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем же
Bash, который его запустил. `candidate.tar` и `sources.sha256` переданы на отдельном диске
только для чтения; после прогона SHA-256 tar и исходников сверены повторно; входы не
изменялись. Сеть в госте не использовалась; veth/CAKE/netns не создавались — очередь менялась
на изолированном e1000 внутри гостя через `sudo -n`, `sysctl net.core.default_qdisc` изменён
только в одноразовой VM.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 03:06:06 UTC,
`reboot: Power down` примерно через 14,8 с (метки ядра 168,76 → 183,56 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,42 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 3 мин 12 с (включая ~151 с ожидания
`networkd-wait-online`). Логи, JUnit, `NATIVE-BEFORE/QDISC/FILTERS/PLAN/CHANGED/RESTORE` и
`SWITCHED` сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные
каталоги удалены; логи, JUnit, параметры очереди и идентификаторы устройств сохранены локально.

## Вывод

Кандидат `a4af1749` добавляет проверку неявной корневой `fq_codel` (`handle 0:`) на том же
прямом устройстве: снимок фиксирует `default_qdisc=fq_codel`, identity (интерфейс, link, путь
устройства, `boot_id`, netns) и точные опции очереди, игнорируя счётчики; отвергает смену
интерфейса/устройства, явный handle, изменение опций или `default_qdisc` во время снимка, фильтры
и непрямые устройства; `verify` требует совпадения schema, identity и queue (снимок с другой
машины отклоняется как `device_changed`). `TARGET` 11/11, `REGRESSION` 42/42; на изолированном
e1000 ядро назначило `fq_codel` с handle `0:`, план вернул её после CAKE в обоих циклах
(`expected_fq_codel_root` → `restored`), `NATIVE_KERNEL_DEFAULT=PASS`; `WAN_DEFAULT=captured`.
Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог
приёмки — **`PASS`**.
