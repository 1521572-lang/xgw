# ThinkCentre · P2 · Сравнение парных замеров CAKE и fq_codel

Проверка автономного расчёта `docs/helpers/m4a_cake_compare.py` по сохранённым данным: медианы
разниц каждой пары для пропускной способности, p95 RTT под нагрузкой и доли потерянных
ICMP-пакетов; в паре проверяются одинаковый бюджет ICMP и корневая очередь каждого прогона,
порядок дисциплин чередуется между парами, суммарная оценка блокируется при дрейфе контрольной
полосы > 15 % от калибровки или отсутствии ответов ICMP. Итог — **`PASS`**: `TARGET` 11/11,
`REGRESSION` 10/10, `REPLAY=PASS`; гость завершён штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-wan-sqm-compare-2026-12-17-a53b39f2` |
| SHA ТЗ (коммит публикации карточки) | `3b422b6a883a2abdecc3453f88ac1125a90293b4` |
| Предыдущий отчёт очереди | `40f72a7688107c04fb6ca1e5e92071d8ee2bfa0c` — предок ТЗ (`2026-12-17T0140Z_p2-wan-sqm-snapshot.md`) |
| Кандидат | `a53b39f2b5eb068ee3e7335281c6b37d2b517f37` |
| Родитель и предок бандла | `cab12b20c144a9f2b38b637e7517b0461a0fa38d` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/wan-sqm-compare-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `fb6a80c7d127b6ccb3fc6da6ff119e6b32a33d61420aa07fdf4fb195fb528eed` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `322a4755245356ce21bd47da15b844309539e3375d0adfdd3e87529257ced929` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/m4a_cake_compare.py`, `tests/test_m4a_cake_compare.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `5a41c56b-f638-4267-96c1-5097154a9d24` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `TARGET` | **PASS** | 11 passed, 0 failed, 0 errors, 0 skipped за 1,86 с (`tests/test_m4a_cake_compare.py`); JUnit: 11 tests, 0 failures |
| `REGRESSION` | **PASS** | 10 passed, 0 failed, 0 errors, 0 skipped за 1,87 с: `test_m4a_cake_bench` 2, `test_wan_sqm_snapshot` 8 |
| `REPLAY` | **PASS** | вход `recorded.json` собран из шести округлённых строк принятого синтетического опыта 7 декабря; `--scope synthetic` → `COMPARE.json`: `status=compared`, `pair_count=3`, `max_fq_codel_drift_percent=5.375`, медианы CAKE−fq_codel совпали с ожидаемыми; `REPLAY=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~13,3 с |

Первая ошибка отсутствует; `FINAL_INPUT_SHA_RC=0` — входы после прогона не изменились.

## Повтор расчёта по синтетическим данным (REPLAY)

Источник исторических данных — принятый синтетический опыт 7 декабря 2026, опубликованный в
отчёте `2026-12-07T1301Z_wave-m4a-cake-adaptive-wan.md` (коммит
`b041f0ac6b1bacf327af67794c8e4b993b106b4d`): шесть опубликованных округлённых строк (три пары,
порядок дисциплин чередуется, калибровка 8,00 Мбит/с). Исходный `Cake.json` в рабочем окружении
отсутствует, поэтому повтор выполнен по округлённым строкам; разница от округления против
исходного файла не измерялась.

Методика: для каждой пары `fq_codel` — контроль; `throughput_percent = (cake_mbps −
fq_codel_mbps) / fq_codel_mbps × 100`; `loaded_p95_ms = cake_p95 − fq_codel_p95` (мс);
`loss_percentage_points = cake_loss_% − fq_codel_loss_%` (п.п.); итог — медиана трёх пар.

| Пара | fq_codel: Мбит/с, p95 мс, потери | CAKE: Мбит/с, p95 мс, потери | Δ пропускной способности | Δ p95 RTT | Δ потерь |
| --- | --- | --- | --- | --- | --- |
| 1 | 8,00; 110,0; 0 % (40/40) | 6,81; 24,0; 0 % (40/40) | **−14,875 %** | **−86,0 мс** | **0,0 п.п.** |
| 2 | 8,43; 92,4; 0 % (40/40) | 7,00; 19,0; 0 % (40/40) | **−16,963 %** | **−73,4 мс** | **0,0 п.п.** |
| 3 | 8,09; 98,2; 0 % (40/40) | 6,88; 28,6; 0 % (40/40) | **−14,957 %** | **−69,6 мс** | **0,0 п.п.** |
| **Медиана** | — | — | **−14,957 %** | **−73,4 мс** | **0,0 п.п.** |

`max_fq_codel_drift_percent = 5,375 %` (максимум по парам: 0 %, 5,375 %, 1,125 % от калибровки
8,00 Мбит/с) — ниже порога 15 %; `status=compared`, `scope=synthetic`, `pair_count=3`. В этом
наборе CAKE ниже по пропускной способности на 14,9–17,0 %, p95 RTT под нагрузкой ниже на
69,6–86,0 мс, потери ICMP одинаковы (0 п.п.). Числа описывают один цикл синтетических замеров;
сравнение на физическом WAN под нагрузкой остаётся отдельной фазой и здесь не выполнялось.

## TARGET: 11/11

| Проверка | Что подтверждено |
| --- | --- |
| `test_comparison_uses_pairs_and_reports_latency_throughput_and_loss` | медианы трёх пар считаются по разницам внутри пар (включая обратный порядок `cake`→`fq_codel`); при одной потерянной посылке в паре 3 (`39/40`) потери дают 2,5 п.п., медиана общих метрик не искажается; приватное имя устройства из входа в результат не попадает |
| `test_control_drift_prevents_pooled_result` | контрольная полоса `fq_codel` 9,30 при калибровке 8,00 → дрейф 16,25 % > 15 %: `status=baseline_drift`, `max_fq_codel_drift_percent=16,25`, сводных `cake_minus_fq_codel` нет |
| `test_accepts_existing_fifteen_percent_boundary` | ровно 15 % дрейфа (9,20 при 8,00) принимается: `status=compared` — прежний порог сохранён |
| `test_total_ping_loss_cannot_look_like_a_latency_improvement` | прогон с `received=0`, `p95_ms=None` → `status=missing_loaded_rtt`, `runs_without_replies=1`, сводных метрик нет (полное отсутствие ответов не выдаётся за улучшение) |
| `test_unpaired_input_cannot_be_compared` | нечётное число прогонов → `expected_complete_pairs` |
| `test_non_alternating_order_is_rejected` | перестановка внутри пары, ломающая чередование первых дисциплин, → `expected_alternating_disciplines` |
| `test_bad_input_cannot_be_used_as_evidence[pair-2-invalid_pair_order]` | неверный номер пары → `invalid_pair_order` |
| `…[receive_mbps-nan-invalid_number]` | `NaN` в пропускной способности → `invalid_number` |
| `…[qdisc-value2-unexpected_root_qdisc]` | корневая очередь не совпадает с дисциплиной (`cake` у `fq_codel`) → `unexpected_root_qdisc` |
| `…[loaded_rtt-value3-unequal_ping_budgets]` | разный бюджет ICMP (`sent=41` против 40) → `unequal_ping_budgets` |
| `…[loaded_rtt-value4-rtt_reported_without_replies]` | `p95` при `received=0` → `rtt_reported_without_replies` |

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU
ожидался тем же Bash, который его запустил. `candidate.tar` и `sources.sha256` переданы на
отдельном диске только для чтения; после прогона SHA-256 tar и исходников сверены повторно;
входы не изменялись. Сеть в госте не использовалась; расчёт автономный, по сохранённым данным,
рабочий шлюз в этой проверке не опрашивался.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 01:53:08 UTC,
`reboot: Power down` примерно через 13,3 с (метки ядра 43,53 → 56,84 с; ожидание остановки snapd),
QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 0,41 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и
замечаний ext4 в журнале нет. От запуска QEMU до выключения — около 1 мин 03 с. Логи, JUnit и файлы
повтора (`recorded.json`, `COMPARE.json`, `REPLAY.log`) сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные
каталоги удалены; логи, JUnit и файлы повтора сохранены локально.

## Вывод

Кандидат `a53b39f2` добавляет автономный расчёт парных замеров CAKE и fq_codel: медианы разниц
пропускной способности (относительно `fq_codel` в паре), p95 RTT (мс) и потерь ICMP (п.п.);
проверяются одинаковый бюджет ICMP, корневая очередь прогона, чередование порядка пар, порог
дрейфа контрольной полосы 15 % и полное отсутствие ответов ICMP; неполные пары, `NaN`,
неверный порядок/очередь/бюджет и `p95` без ответов отклоняются. `TARGET` 11/11, `REGRESSION`
10/10, `REPLAY=PASS`: по шести опубликованным строкам синтетического опыта 7 декабря медианы
CAKE−fq_codel — `−14,957 %` пропускной способности, `−73,4 мс` p95 RTT, `0,0 п.п.` потерь,
`max_fq_codel_drift_percent=5,375 %` (ниже 15 %). Гость завершён штатно (`SHUTDOWN=PASS`);
рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
