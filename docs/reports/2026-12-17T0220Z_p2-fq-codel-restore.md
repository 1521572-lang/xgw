# ThinkCentre · P2 · Репетиция восстановления fq_codel

Проверка `docs/helpers/fq_codel_restore.py`: план восстановления одиночной корневой `fq_codel`
из снимка `tc -j -d qdisc show` (handle, параметры, единицы, ECN/ce_threshold/селектор) и проверка
точного совпадения после восстановления; отказ при неизвестных опциях, фильтрах, дополнительных
очередях, неподходящей очереди ядра и alter-снимке; на хосте — только план по read-only снимку
рабочего WAN. Итог — **`FAIL`**: `PIN`/`IMAGE`/`PACKAGES`/`TARGET` 16/16/`REGRESSION` 21/21/
`CAKE_SWITCH=PASS`/`WAN_PLAN` (`planned`, `kernel_default`)/`SHUTDOWN` прошли, но **`NATIVE` — FAIL
(RC=1)**: после применения плана `fq_codel` к veth параметры `target`, `interval` и `ce_threshold`
уменьшились ещё на 1 мкс, и проверка восстановления вернула `queue_changed` вместо `restored`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-restore-2026-12-17-1542f0d9` |
| SHA ТЗ (коммит публикации карточки) | `c70ae866a7326ca8cb51f217eb108a9851293559` |
| Предыдущий отчёт очереди | `f9f5b98ec66219a6b7264ebe582dc5366b52e2b8` — предок ТЗ (`2026-12-17T0200Z_p2-wan-sqm-compare.md`) |
| Кандидат | `1542f0d92c2021c42cf8d936bef4a71e1fea1f4f` |
| Родитель и предок бандла | `2badd49251f1930d44309539912c9d025ab32fd6` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/fq-codel-restore-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `9e1c45c584ec55d14f6822ecb59af1305ca0a3888a846a8723adcce8047ea5fa` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a659d83713248ff42c2a3aa33059aaed0a7f874182cf1b6d6d4ed68ec437af23` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/fq_codel_restore.py`, `tests/test_fq_codel_restore.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0-1ubuntu6.4 (`ip`/`tc` 6.1.0), Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `62c55f2f-8d8a-4147-8d08-eeb4982a5e65` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `TARGET` | **PASS** | 16 passed, 0 failed, 0 errors, 0 skipped за 2,70 с (`tests/test_fq_codel_restore.py`); JUnit: 16 tests, 0 failures |
| `REGRESSION` | **PASS** | 21 passed, 0 failed, 0 errors, 0 skipped за 2,11 с: `test_m4a_cake_bench` 2, `test_m4a_cake_compare` 11, `test_wan_sqm_snapshot` 8 |
| `CAKE_SWITCH` | **PASS** | в гостевом veth `wan0` замена корневой очереди на `cake bandwidth 10mbit` прошла; `switched.json` содержит корень `cake` (`handle 2a:`); проверка `--restored switched.json` вернула код 1 и `{"status":"blocked","reason":"expected_fq_codel_root"}` — как и требуется для изменившейся очереди |
| `NATIVE` | **FAIL (RC=1)** | после применения `restore_argv` из `PLAN.json` к veth восстановленный снимок отличается от исходного: `target` 6999→6998, `interval` 109999→109998, `ce_threshold` 1999→1998 мкс; `--restored after.json before.json` → `{"status":"blocked","reason":"queue_changed"}`; `NATIVE=PASS` не достигнут |
| `WAN_PLAN` | **PASS (план)** | read-only снимок WAN на хосте: `status=planned`, `mode=kernel_default` (корневая `fq_codel` с handle `0:`, фильтров нет, `net.core.default_qdisc=fq_codel`); команда плана остаётся в приватном файле, проверка реального восстановления на отдельной установке не выполнялась; имя WAN, вывод `tc` и argv в отчёт не переносятся |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~3,9 с |

Незавершённых фаз нет; первая ошибка — `NATIVE` (`queue_changed`). `FINAL_INPUT_SHA_RC=0` —
входы после прогона не изменились.

## NATIVE: причина отказа

В гостевом netns создан veth `wan0`/`peer0` (без IP), исходная очередь задана командой карточки:

```
tc qdisc replace dev wan0 root handle 1a: fq_codel limit 2048 flows 512 quantum 1000 \
    target 7ms interval 110ms memory_limit 4194304 drop_batch 32 noecn \
    ce_threshold 2ms ce_threshold_selector 0x1/0x3
```

`tc -j -d qdisc show` в `before.json` вернул нормализованные значения:
`target=6999`, `interval=109999`, `ce_threshold=1999` (мкс). `PLAN.json` (mode `explicit`) повторил
эти значения (`6999us`, `109999us`, `1999us`) и handle `1a:`; остальные параметры
(`limit 2048`, `flows 512`, `quantum 1000`, `memory_limit 4194304`, `drop_batch 32`, `noecn`,
`ce_threshold_selector 0x1/0x3`) совпали с исходными.

После переключения на `cake` (PASS) и применения `restore_argv` из плана к тому же veth `tc -j -d`
в `after.json` дал `target=6998`, `interval=109998`, `ce_threshold=1998`. Точное сравнение
`before != after` → `RESTORE.json`: `{"status":"blocked","reason":"queue_changed"}`, `NATIVE RC=1`.
Netns удалён обработчиком `trap`; проверка отсутствия `/run/netns/<lab>` до строки `NATIVE=PASS`
не дошла.

Причина: `tc`/ядро при каждом `qdisc replace` с временными параметрами `fq_codel` нормализует
`target`/`interval`/`ce_threshold` на 1 мкс меньше запрошенного (7ms → 6999us, 110ms → 109999us,
2ms → 1999us); значения из `tc -j -d` не являются неподвижной точкой — повторное применение
уменьшает их ещё на 1 мкс. `restore_plan` переносит нормализованные значения как есть, поэтому
точное восстановление исходной конфигурации на реальном `tc` не достигается. `TARGET` 16/16
использует синтетические снимки (`target=7000` → `7000us`) и не моделирует эту нормализацию, а
`CAKE_SWITCH`/проверка изменившейся очереди прошли. Требуется доработка кандидата: план должен
компенсировать округление единиц/тиков (или иначе обеспечивать round-trip), чтобы после
`tc qdisc replace` конфигурация точно совпадала с исходной; затем повторить `NATIVE`.

## TARGET: 16/16

- `test_explicit_queue_preserves_handle_units_and_disabled_ecn`: handle `1a:`, `target 7000us`,
  `interval 110000us`, `memory_limit 4194304`, `drop_batch 32`, `noecn`,
  `ce_threshold 2000us`, `ce_threshold_selector 0x1/0x3` — единицы и селектор сохранены.
- `test_default_queue_requires_matching_kernel_default`: handle `0:` при
  `default_qdisc=fq_codel` → `kernel_default` с `tc qdisc del dev wan0 root`; при `cake` →
  `kernel_default_is_not_fq_codel`.
- `test_unrestorable_metadata_is_rejected`: `kind=cake`, `dev` mismatch → `expected_fq_codel_root`;
  `handle 1:2` → `invalid_handle`; `offloaded`/`ingress_block` → `unsupported_queue_attachment`.
- `test_unrestorable_options_are_rejected`: неизвестная опция → `unsupported_options`;
  `drop_batch=None`, `target=True`, `memory_limit=2**32-1`, `selector=255`, `ecn="on"` →
  `invalid_option`.
- `test_additional_qdisc_or_filter_blocks_restore`: дополнительный `clsact` →
  `expected_single_root`; непустой список фильтров → `expected_empty_root_filters`.
- `test_verify_ignores_counters_but_checks_queue_options[False|True]`: `refcnt`/`drops`
  игнорируются; изменение `ecn` → `queue_changed`, без изменений → `restored`.

## WAN_PLAN и приватность

На хосте ThinkCentre снимок WAN снят только на чтение (`tc -j -d qdisc show`, `tc -j filter show
root`); `WAN-PLAN.json` — `status=planned`, `mode=kernel_default`; реальное восстановление на
рабочем WAN не применялось и не проверялось (для `kernel_default` карточка требует отдельной
установки перед полевым применением). Имя рабочего интерфейса, `WAN-QDISC.json`,
`WAN-FILTERS.json`, `WAN-PLAN.json` (включая argv) сохранены локально в `logs/` и в отчёт не
переносились. Диагностические значения `target`/`interval`/`ce_threshold` выше относятся к
гостевому тестовому veth `wan0`, а не к рабочему WAN.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU
ожидался тем же Bash, который его запустил. `candidate.tar` и `sources.sha256` переданы на
отдельном диске только для чтения; после прогона SHA-256 tar и исходников сверены повторно;
входы не изменялись. Сеть в госте не использовалась; veth, `tc`-очереди и netns создавались и
удалялись только в госте через `sudo -n`.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 02:14:32 UTC,
`reboot: Power down` примерно через 3,9 с (метки ядра 84,62 → 88,50 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,41 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 1 мин 45 с. Логи, JUnit и файлы повтора
(`before.json`, `switched.json`, `after.json`, `PLAN.json`, `CHANGED.json`, `RESTORE.json`) сохранены
локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные
каталоги удалены; логи, JUnit и приватные снимки сохранены локально.

## Вывод

Кандидат `1542f0d9` добавляет планировщик восстановления `fq_codel` и проверку точного совпадения:
`TARGET` 16/16 (handle/единицы/`noecn`/ECN-селектор; `kernel_default` только при
`default_qdisc=fq_codel`; отказы при неизвестных опциях, неверных типах/диапазонах, фильтрах,
дополнительных очередях, неподходящем root/dev/handle/attachment; `refcnt`/`drops` игнорируются,
изменение опций → `queue_changed`) и `REGRESSION` 21/21 прошли; план по WAN — `planned`,
`kernel_default`; `CAKE_SWITCH=PASS`; но **`NATIVE` провален**: на реальном `tc` нормализованные
`target`/`interval`/`ce_threshold` (6999/109999/1999 мкс) после применения плана становятся
6998/109998/1998 мкс, и восстановление отклоняется как `queue_changed`. Требуется исправить
единицы/округление в плане восстановления и повторить `NATIVE`; итог приёмки — **`FAIL`**.
Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
