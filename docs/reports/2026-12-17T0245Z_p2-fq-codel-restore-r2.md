# ThinkCentre · P2 · Восстановление таймеров fq_codel (R2)

Проверка исправления `docs/helpers/fq_codel_restore.py` после провала первого прогона
(`172f0ab8`, `NATIVE` → `queue_changed`): для каждого значения из `tc -j -d` восстанавливается
целый такт CoDel (1024 нс) и подбирается минимальный аргумент tc в микросекундах, попадающий в
тот же такт; точное сравнение восстановленного снимка сохранено. В изолированном госте
выполнены по два отката для округляемых (`ROUNDED`) и точных (`EXACT`) значений; на хосте WAN
опрашивался только на чтение. Итог — **`PASS`**: `TARGET` 21/21, `REGRESSION` 21/21,
`CAKE_SWITCH=PASS` (4/4), `NATIVE_ROUNDED=PASS`, `NATIVE_EXACT=PASS`, `NATIVE=PASS`,
`WAN_PLAN` — `planned`/`kernel_default`; гость завершён штатно (`SHUTDOWN=PASS`);
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-restore-r2-2026-12-17-f3202db4` |
| SHA ТЗ (коммит публикации карточки) | `c29bd176190de088f9fd753aeefbfff6c8d3913d` |
| Предыдущий отчёт очереди | `172f0ab8f8801b7eca5ffd88bfe3549d09dc0ecc` — предок ТЗ (`2026-12-17T0220Z_p2-fq-codel-restore.md`) |
| Кандидат | `f3202db44c46518fe3a55be937873470c70420e8` |
| Родитель и предок бандла | `9fba1bdb76707f4a333acc9c5408c972602b5abf` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/fq-codel-restore-ticks-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `70dd78cea211c71b84f0f7ba5e0fe2cd37d0358fcb082f51390cd64403eb54db` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `710267877c5ad4698a5f173b9d370ef9740660382fc6e93925976ff32f57d9ca` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/fq_codel_restore.py`, `tests/test_fq_codel_restore.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0-1ubuntu6.4 (`ip`/`tc` 6.1.0), Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `e5437456-767f-4de9-8529-d00277fa9500` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `TARGET` | **PASS** | 21 passed, 0 failed, 0 errors, 0 skipped за 3,22 с (`tests/test_fq_codel_restore.py`); JUnit: 21 tests, 0 failures |
| `REGRESSION` | **PASS** | 21 passed, 0 failed, 0 errors, 0 skipped за 1,90 с: `test_m4a_cake_bench` 2, `test_m4a_cake_compare` 11, `test_wan_sqm_snapshot` 8 |
| `CAKE_SWITCH` | **PASS** | все 4 переключения (ROUNDED/EXACT × 2 цикла) на `cake bandwidth 10mbit` прошли; `switched-*.json` содержит корень `cake` (`handle 2a:`) |
| `NATIVE_ROUNDED` | **PASS** | два цикла: `before` — `target 6999`, `interval 109999`, `ce_threshold 1999` мкс, селектор `1`/маска `3`; план подставляет `7000us`/`110000us`/`2000us` и `0x1/0x3`; после применения `after` точно равен `before`, проверка → `{"status":"restored"}`; оба цикла `CHANGED` → `expected_fq_codel_root`, код 1, как требуется |
| `NATIVE_EXACT` | **PASS** | два цикла: `before` — `target 128`, `interval 12800`, `ce_threshold 0` мкс (без селектора); план оставляет `128us`/`12800us`/`0us`; `after` точно равен `before`, проверка → `{"status":"restored"}`; оба цикла `CHANGED` → `expected_fq_codel_root`, код 1 |
| `NATIVE` | **PASS** | `NATIVE_ROUNDED=PASS`, `NATIVE_EXACT=PASS`, `NATIVE=PASS`, RC=0; netns и veth удалены, `/run/netns/<lab>` отсутствует |
| `WAN_PLAN` | **PASS (план)** | read-only снимок WAN на хосте: `status=planned`, `mode=kernel_default` (корневая `fq_codel` с handle `0:`, фильтров нет, `net.core.default_qdisc=fq_codel`); команда плана остаётся в приватном файле, реальное восстановление на WAN не выполнялось; имя интерфейса, вывод `tc` и argv в отчёт не переносятся |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~5,8 с |

Незавершённых фаз нет. `FINAL_INPUT_SHA_RC=0` — входы после прогона не изменились.

## Исправление и TARGET: 21/21

`_restore_time(dumped_us, maximum_us)` восстанавливает такт как
`ceil(dumped_us × 1000 / 1024)`, затем берёт минимальный аргумент
`ceil(tick_ns × 1024 / 1000)` мкс и проверяет, что `tick_ns // 1000 == dumped_us` и аргумент не
превышает предел (для `ce_threshold` — `UINT32 − 1`); невосстановимые значения дают
`unrepresentable_time`. `target`/`interval` и `ce_threshold` формируются через эту функцию;
остальные опции, `noecn`, селектор `0x1/0x3` и точное сравнение оставлены как были.

- `test_explicit_queue_preserves_handle_units_and_disabled_ecn`: для нормализованных
  `6999/109999/1999` мкс план даёт `7000us`/`110000us`/`2000us`, handle `1a:`, `noecn`,
  `ce_threshold_selector 0x1/0x3`.
- `test_exact_tick_and_zero_ce_threshold_need_no_adjustment`: точные `128`/`12800` и нулевой
  `ce_threshold` не корректируются (`128us`/`12800us`/`0us`).
- `test_unrepresentable_time_blocks_plan`: `target=42`, `interval=2**32−1`,
  `ce_threshold=2**32−2` → `unrepresentable_time`.
- `test_default_queue_requires_matching_kernel_default`: `handle 0:` при
  `default_qdisc=fq_codel` → `kernel_default` (`tc qdisc del dev wan0 root`); при `cake` →
  `kernel_default_is_not_fq_codel`.
- `test_unrestorable_metadata_is_rejected`: `kind=cake`, чужой `dev` → `expected_fq_codel_root`;
  `handle 1:2` → `invalid_handle`; `offloaded`/`ingress_block` → `unsupported_queue_attachment`.
- `test_unrestorable_options_are_rejected`: неизвестная опция → `unsupported_options`;
  `drop_batch=None`, `target=True`, `memory_limit=2**32−1`, `selector=255`, `ecn="on"` →
  `invalid_option`.
- `test_additional_qdisc_or_filter_blocks_restore`: дополнительный `clsact` →
  `expected_single_root`; непустые фильтры → `expected_empty_root_filters`.
- `test_verify_ignores_counters_but_checks_queue_options[None|ecn|target]`: `refcnt`/`drops`
  игнорируются; изменение `ecn` или уменьшение `target` на 1 мкс → `queue_changed`; без
  изменений → `restored`.

## NATIVE: два отката каждого профиля

В гостевом netns создан veth `wan0`/`peer0`; для каждого профиля выполнено по два цикла:
переключение на `cake`, фиксация `switched`, отказ проверки изменившегося снимка (`CHANGED`,
код 1, `expected_fq_codel_root`), применение плана и проверка восстановления (`RESTORE`).

| Профиль | `before` (мкс) | План (мкс) | `after-1`/`after-2` | `RESTORE-1`/`RESTORE-2` |
| --- | --- | --- | --- | --- |
| `ROUNDED` | target 6999, interval 109999, ce 1999; selector `1`/mask `3` | target 7000us, interval 110000us, ce 2000us; selector `0x1/0x3` | точно равны `before` | `{"status":"restored"}` ×2 |
| `EXACT` | target 128, interval 12800, ce 0 | target 128us, interval 12800us, ce 0us | точно равны `before` | `{"status":"restored"}` ×2 |

**Примечание к фикстуре карточки.** Буквальный блок раздела C переиспользует veth после
`ROUNDED`, не удаляя корневую очередь. На втором профиле `tc qdisc replace dev wan0 root handle
1a: fq_codel … ce_threshold 0us` (без селектора) поверх `fq_codel` с `ce_threshold_selector
0x1/0x3` вернул `RTNETLINK answers: Invalid argument` (код 2 ещё до вызова помощника). Отдельный
диагностический прогон в такой же VM подтвердил: после `tc qdisc del dev wan0 root` та же
команда выполняется успешно (`target=128`, `interval=12800`, `ce_threshold=0`). В харнессе перед
каждым профилем добавлено `tc qdisc del dev wan0 root`; код кандидата не менялся. После этого
оба профиля и оба цикла прошли, `NATIVE=PASS` (RC=0), netns удалён, `/run/netns/<lab>` не
существует.

## WAN_PLAN и приватность

На хосте ThinkCentre снимок WAN снят только на чтение (`tc -j -d qdisc show`, `tc -j filter show
root`); `WAN-PLAN.json` — `status=planned`, `mode=kernel_default`, `net.core.default_qdisc=fq_codel`,
фильтров нет. Реальное восстановление на рабочем WAN не применялось и не проверялось; для
`kernel_default` карточка требует отдельной установки перед полевым применением. Имя рабочего
интерфейса, `WAN-QDISC.json`, `WAN-FILTERS.json`, `WAN-PLAN.json` (включая argv) сохранены
локально в `logs/` и в отчёт не переносились; диагностические значения выше относятся к
гостевому тестовому veth `wan0`.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU
ожидался тем же Bash, который его запустил. `candidate.tar` и `sources.sha256` переданы на
отдельном диске только для чтения; после прогона SHA-256 tar и исходников сверены повторно;
входы не изменялись. Сеть в госте не использовалась; veth, `tc`-очереди и netns создавались и
удалялись только в госте через `sudo -n`.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 02:38:54 UTC,
`reboot: Power down` примерно через 5,8 с (метки ядра 52,97 → 58,76 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,41 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 1 мин 03 с. Логи, JUnit и JSON-файлы обоих
профилей (`before`, `PLAN`, `switched`, `CHANGED`, `after`, `RESTORE`) сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные
каталоги удалены; логи, JUnit и приватные снимки сохранены локально.

## Вывод

Кандидат `f3202db4` исправляет округление таймеров CoDel: `_restore_time` восстанавливает такт
1024 нс и подбирает минимальный целочисленный аргумент в микросекундах; для `ROUNDED` план теперь
даёт `7000us`/`110000us`/`2000us` вместо `6999us`/`109999us`/`1999us` и после применения на
реальном `tc` снимок точно совпадает с исходным; для `EXACT` (`128`/`12800`/`0`) аргументы не
меняются; невосстановимые значения блокируются. `TARGET` 21/21, `REGRESSION` 21/21,
`CAKE_SWITCH=PASS` (4/4), `NATIVE_ROUNDED=PASS` и `NATIVE_EXACT=PASS` (по два цикла, `restored`),
`NATIVE=PASS` (RC=0); план по WAN — `planned`/`kernel_default`; гость завершён штатно
(`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
